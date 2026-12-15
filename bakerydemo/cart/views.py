from decimal import Decimal

from django.contrib import messages
from django.db import transaction
from django.http import (
    Http404,
    HttpRequest,
    HttpResponse,
    HttpResponseBadRequest,
    HttpResponseRedirect,
)
from django.shortcuts import get_object_or_404, render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import (
    require_GET,
    require_http_methods,
    require_POST,
)

from bakerydemo.breads.models import BreadPage, BreadsIndexPage
from bakerydemo.cart.forms import CheckoutForm
from bakerydemo.cart.models import Order, OrderItem
from bakerydemo.cart.session_cart import Cart
from bakerydemo.payments import get_provider

CENT = Decimal("0.01")


def _safe_redirect(request: HttpRequest) -> HttpResponseRedirect:
    next_url = request.POST.get("next", "")
    if next_url and url_has_allowed_host_and_scheme(
        next_url,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        return HttpResponseRedirect(next_url)
    return HttpResponseRedirect(reverse("cart:cart"))


def _build_lines(cart: Cart) -> tuple[list[dict], Decimal]:
    ids = [int(key) for key in cart.lines]
    pages = {page.pk: page for page in BreadPage.objects.live().filter(pk__in=ids)}
    cart.clear_ids([page_id for page_id in ids if page_id not in pages])

    lines = []
    grand_total = Decimal("0.00")
    for key, line in cart.lines.items():
        unit_price = Decimal(line["unit_price"])
        line_total = (unit_price * line["quantity"]).quantize(CENT)
        grand_total += line_total
        lines.append(
            {
                "page": pages[int(key)],
                "quantity": line["quantity"],
                "unit_price": unit_price,
                "line_total": line_total,
            }
        )

    return lines, grand_total.quantize(CENT)


@require_GET
def cart_view(request: HttpRequest) -> HttpResponse:
    lines, grand_total = _build_lines(Cart(request))

    index_page = BreadsIndexPage.objects.live().first()
    return render(
        request,
        "cart/cart_page.html",
        {
            "lines": lines,
            "grand_total": grand_total,
            "breads_index_url": index_page.url if index_page else "/",
        },
    )


@require_POST
def add_view(request: HttpRequest, page_id: int) -> HttpResponse:
    page = get_object_or_404(BreadPage.objects.live(), pk=page_id)
    if page.price is None:
        return HttpResponseBadRequest("This bread cannot be added to the cart.")
    Cart(request).add(page)
    return _safe_redirect(request)


@require_POST
def update_view(request: HttpRequest, page_id: int) -> HttpResponse:
    try:
        quantity = int(request.POST.get("quantity", ""))
    except ValueError:
        return HttpResponseBadRequest("Quantity must be a whole number.")
    cart = Cart(request)
    if not cart.has(page_id):
        raise Http404("Item not in cart")
    cart.set_quantity(page_id, quantity)
    return HttpResponseRedirect(reverse("cart:cart"))


@require_POST
def remove_view(request: HttpRequest, page_id: int) -> HttpResponse:
    Cart(request).remove(page_id)
    return HttpResponseRedirect(reverse("cart:cart"))


@require_http_methods(["GET", "POST"])
def checkout_view(request: HttpRequest) -> HttpResponse:
    lines, grand_total = _build_lines(Cart(request))
    if not lines:
        messages.info(
            request, "Your cart is empty. Add some items before checking out."
        )
        return HttpResponseRedirect(reverse("cart:cart"))
    form = CheckoutForm(request.POST or None, initial=request.session.get("checkout"))
    if request.method == "POST" and form.is_valid():
        cleaned = form.cleaned_data
        provider = get_provider(cleaned["payment_method"])
        result = provider.charge(grand_total, "EUR", "Bakery order")
        if not result.success:
            form.add_error(
                "payment_method", "Payment could not be processed. Please try again."
            )
        else:
            with transaction.atomic():
                order = Order.objects.create(
                    billing_email=cleaned["billing_email"],
                    billing={
                        key: value
                        for key, value in cleaned.items()
                        if key.startswith("billing_")
                    },
                    delivery={
                        key: value
                        for key, value in cleaned.items()
                        if key.startswith("delivery_")
                    },
                    lines=[
                        {
                            "title": line["page"].title,
                            "quantity": line["quantity"],
                            "unit_price": str(line["unit_price"]),
                            "line_total": str(line["line_total"]),
                        }
                        for line in lines
                    ],
                    total=grand_total,
                    currency="EUR",
                    payment_provider=provider.key,
                    payment_method_label=provider.label,
                    payment_status=result.status,
                    status="paid" if result.status == "paid" else "new",
                    payment_reference=result.reference,
                )
                OrderItem.objects.bulk_create(
                    [
                        OrderItem(
                            order=order,
                            bread_name=line["page"].title,
                            unit_price=line["unit_price"],
                            quantity=line["quantity"],
                            line_total=line["line_total"],
                        )
                        for line in lines
                    ]
                )
            Cart(request).clear_ids([line["page"].pk for line in lines])
            request.session["checkout"] = cleaned
            request.session["last_order_number"] = order.order_number
            return HttpResponseRedirect(reverse("cart:order_confirmation"))
    return render(
        request,
        "cart/checkout.html",
        {"form": form, "lines": lines, "grand_total": grand_total},
    )


@require_GET
def order_confirmation_view(request: HttpRequest) -> HttpResponse:
    number = request.session.get("last_order_number")
    order = Order.objects.filter(order_number=number).first() if number else None
    if order is None:
        return HttpResponseRedirect(reverse("cart:cart"))
    return render(request, "cart/order_confirmation.html", {"order": order})
