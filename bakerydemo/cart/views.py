import logging
from decimal import Decimal

from django.contrib import messages
from django.db import DatabaseError, transaction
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
from bakerydemo.cart.session_cart import Cart
from bakerydemo.orders.models import Order, OrderItem
from bakerydemo.payments import get_provider

logger = logging.getLogger(__name__)

CENT = Decimal("0.01")
ADDRESS_NAMES = (
    "first_name",
    "last_name",
    "address_line1",
    "city",
    "postal_code",
    "country",
)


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
    cart = Cart(request)
    lines, grand_total = _build_lines(cart)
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
            use_billing = cleaned.get("same_as_billing") or not any(
                cleaned.get(f"delivery_{name}") for name in ADDRESS_NAMES
            )
            source = "billing" if use_billing else "delivery"
            address = {
                f"billing_{name}": cleaned[f"billing_{name}"] for name in ADDRESS_NAMES
            }
            address.update(
                {
                    f"delivery_{name}": cleaned[f"{source}_{name}"]
                    for name in ADDRESS_NAMES
                }
            )
            try:
                with transaction.atomic():
                    order = Order.objects.create(
                        status="completed",
                        billing_email=cleaned["billing_email"],
                        total=grand_total,
                        currency="EUR",
                        payment_provider=provider.key,
                        payment_method_label=provider.label,
                        payment_status=result.status,
                        payment_reference=result.reference,
                        **address,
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
            except DatabaseError:
                logger.exception("Order could not be saved")
                form.add_error(None, "We could not save your order. Please try again.")
            else:
                cart.clear()
                request.session["checkout"] = cleaned
                request.session["last_order_number"] = order.order_number
                return HttpResponseRedirect(
                    reverse("cart:order_confirmation", args=[order.order_number])
                )
    return render(
        request,
        "cart/checkout.html",
        {"form": form, "lines": lines, "grand_total": grand_total},
    )


@require_GET
def order_confirmation_view(request: HttpRequest, order_number: str) -> HttpResponse:
    if request.session.get("last_order_number") != order_number:
        return HttpResponseRedirect("/")
    order = get_object_or_404(
        Order.objects.prefetch_related("items"), order_number=order_number
    )
    return render(request, "cart/order_confirmation.html", {"order": order})
