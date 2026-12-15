from decimal import Decimal

from django.contrib import messages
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
        request.session["checkout"] = form.cleaned_data
        messages.success(request, "Your checkout details have been saved.")
        return HttpResponseRedirect(reverse("cart:checkout"))
    return render(
        request,
        "cart/checkout.html",
        {"form": form, "lines": lines, "grand_total": grand_total},
    )
