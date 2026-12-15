# Technical design: Place order, confirmation message and cart clearing

## 1. Overview
A valid checkout submit with a successful payment persists an `Order` plus one `OrderItem` per cart line (name, unit price and line total snapshotted), empties the session cart, and redirects to a confirmation page showing the order number and a link home. A validation error or payment failure creates nothing and leaves the cart untouched.

Today (`app/bakerydemo/cart/views.py` `checkout_view`) a successful payment creates a `bakerydemo.cart.models.Order` with JSON `lines`, stores the form in `session["checkout"]`, flashes messages and redirects back to checkout. The cart is never cleared. The intent asks for `Order`/`OrderItem` in a new app, so the existing `cart.Order` is replaced by `orders.Order` (the old table is dropped; assumption: demo data, no orders worth keeping).

## 2. Architecture changes
- New Django app `bakerydemo.orders` (models + migration only) with `Order` and `OrderItem`.
- `cart.Order` is removed (cart migration `0002_delete_order`). The Wagtail admin `OrderViewSet` (in `cart/wagtail_hooks.py`, url namespace `orders`) now points to `orders.Order`.
- `Cart` gets a `clear()` method.
- `checkout_view` saves order + items in one DB transaction, clears the cart only after commit, stores the order number in the session, and redirects to a new confirmation view (placed in the cart app so root urls do not change).
- Assumption: the cart app is already mounted under a prefix in the root urls (not inspected; search budget exhausted). The new route is added to `cart/urls.py` only.

## 3. Files to create or modify
| File | Action | Purpose |
|---|---|---|
| bakerydemo/orders/__init__.py | CREATE | package marker |
| bakerydemo/orders/apps.py | CREATE | `OrdersConfig`, name `bakerydemo.orders`, label `orders` |
| bakerydemo/orders/models.py | CREATE | `Order`, `OrderItem` |
| bakerydemo/orders/migrations/__init__.py | CREATE | package marker |
| bakerydemo/orders/migrations/0001_initial.py | CREATE | creates both tables (generate with makemigrations) |
| bakerydemo/settings/base.py | MODIFY | add `"bakerydemo.orders"` to INSTALLED_APPS next to `bakerydemo.cart` (a new app must be registered; cart's presence is known from a previous run's build summary) |
| bakerydemo/cart/models.py | MODIFY | remove `Order` (seen in search hit); leave module empty/docstring |
| bakerydemo/cart/migrations/0002_delete_order.py | CREATE | `DeleteModel("Order")`, depends on `("cart", "0001_initial")` |
| bakerydemo/cart/session_cart.py | MODIFY | add `clear()` (file read) |
| bakerydemo/cart/views.py | MODIFY | `checkout_view` writes orders-app models, clears cart, redirects; new `order_confirmation_view`; `Order` import now from orders (file read) |
| bakerydemo/cart/urls.py | MODIFY | add `confirmation/<str:order_number>/` route named `order_confirmation` (search hit) |
| bakerydemo/cart/wagtail_hooks.py | MODIFY | import `Order` from `bakerydemo.orders.models`; add `order_number`, `status` to list/inspect fields (file read) |
| bakerydemo/templates/cart/order_confirmation.html | CREATE | confirmation page |
| bakerydemo/orders/tests/__init__.py | CREATE | Tester: package marker |
| bakerydemo/orders/tests/test_orders.py | CREATE | Tester: tests for AC-1..AC-5 |
| bakerydemo/cart/tests/test_checkout_payment.py | MODIFY | Tester: imports `cart.models.Order`, asserts `order.lines[0]["title"]`, redirect to checkout, flash text (file read) |

### 3b. Candidates to confirm
- `bakerydemo/cart/tests/test_checkout.py` - search for `assertRedirects(` with the checkout URL, `"checkout" in`, `Your checkout details have been saved`, `bakerydemo.cart.models`. Change only if it asserts the old success redirect/flash/import.
- `bakerydemo/templates/cart/checkout.html` - search `Save checkout details`; rename the button to "Place order" only if no test asserts the old label (not required by the ACs; default: leave unchanged).
- Any other file importing `Order` from the cart app - text-search `cart.models import Order`; repoint to `bakerydemo.orders.models`.

## 4. Implementation plan
1. Create the `orders` app. `apps.py`: `name = "bakerydemo.orders"`, `default_auto_field = "django.db.models.BigAutoField"`.
2. `Order` model (section 5). `save()` generates `order_number` on first save: `"BK-"` + 8 chars from `"ABCDEFGHJKLMNPQRSTUVWXYZ23456789"` using `secrets.choice`; retry up to 5 times if it exists (DB unique constraint is the final guard). `__str__` returns `f"Order {self.order_number}"`.
3. `OrderItem` model: FK to `Order` (`related_name="items"`, CASCADE), no FK to the bread page (pure snapshot, so later price/title changes or page deletion never alter history).
4. Add `"bakerydemo.orders"` to INSTALLED_APPS. Remove `Order` from `cart/models.py`. Run `makemigrations orders cart`; the cart migration must be named `0002_delete_order`.
5. `Cart.clear()`: `self.lines = {}; self.session.pop(SESSION_KEY, None); self.session.modified = True`.
6. `checkout_view` POST success branch (after `result.success`). Keep the `Cart` instance in a local `cart` variable:
```
delivery values = billing values (renamed delivery_*) if cleaned["same_as_billing"] or all delivery_* blank
try:
    with transaction.atomic():
        order = Order.objects.create(status="completed", billing_*/delivery_* fields, billing_email,
                  total=grand_total, currency="EUR", payment_provider=provider.key,
                  payment_method_label=provider.label, payment_status=result.status,
                  payment_reference=result.reference)
        OrderItem.objects.bulk_create([OrderItem(order=order, bread_name=l["page"].title,
                  unit_price=l["unit_price"], quantity=l["quantity"], line_total=l["line_total"]) for l in lines])
except DatabaseError:
    logger.exception("Order could not be saved")
    form.add_error(None, "We could not save your order. Please try again.")
else:
    cart.clear()                                   # only after the transaction committed
    request.session["checkout"] = cleaned          # keeps existing prefill behaviour
    request.session["last_order_number"] = order.order_number
    return HttpResponseRedirect(reverse("cart:order_confirmation", args=[order.order_number]))
```
   Remove the two `messages.success` calls (the confirmation page replaces them). Invalid form and payment failure keep today's behaviour: re-render with errors, nothing saved, cart untouched. Unit prices come from `lines` (the session snapshot taken when the item was added), i.e. the price the visitor saw.
7. `order_confirmation_view(request, order_number)` with `@require_GET`: if `request.session.get("last_order_number") != order_number` redirect to `/` (leaks nothing). Otherwise `get_object_or_404(Order.objects.prefetch_related("items"), order_number=order_number)` and render `cart/order_confirmation.html` with `order`. No state change, so a refresh is safe.
8. Template `order_confirmation.html`: extends `base.html` like `cart/checkout.html`; `<h1>Thank you for your order</h1>`, `<p role="status">Your order has been placed.</p>`, `<p>Order number: <strong>{{ order.order_number }}</strong></p>`, an items table (`th scope="col"`: item, qty, unit price, line total, plus order total), and `<a href="/">Back to the home page</a>` (use `{% url 'home' %}` only if that name is verified to exist; otherwise literal `/`). Do not include the messages partial (it titles everything "Error").
9. Admin hook: change the import; add `order_number` and `status` to `list_display` and `inspect_view_fields`. Keep `panels = [FieldPanel("payment_status")]` and the `orders` namespace so existing admin tests keep working.
10. Update `test_checkout_payment.py` for the new model: import path, `order.items.get().bread_name` instead of `order.lines[0]["title"]`, redirect to confirmation, drop the flash-message assertion.

## 5. Data model changes
`orders.Order`
- `order_number` CharField(20, unique=True, editable=False)
- `created_at` DateTimeField(auto_now_add)
- `status` CharField(20, choices completed/"Completed", default "completed"); an Order is only created after payment success
- `billing_first_name`, `billing_last_name` CharField(100); `billing_email` EmailField; `billing_address_line1` CharField(200); `billing_city` CharField(100); `billing_postal_code` CharField(20); `billing_country` CharField(100)
- `delivery_first_name`, `delivery_last_name`, `delivery_address_line1`, `delivery_city`, `delivery_postal_code`, `delivery_country`: same types and sizes as billing
- `total` Decimal(10,2); `currency` CharField(3, default "EUR")
- `payment_provider` CharField(50); `payment_method_label` CharField(100); `payment_status` CharField(20, choices pending/paid/failed, default "pending"); `payment_reference` CharField(100, blank=True)
- Meta `ordering = ["-created_at"]`

`orders.OrderItem`
- `order` FK(Order, CASCADE, related_name="items")
- `bread_name` CharField(255); `unit_price` Decimal(10,2); `quantity` PositiveIntegerField; `line_total` Decimal(10,2)
- Meta `ordering = ["id"]`

Migrations: `orders/0001_initial`, `cart/0002_delete_order` (drops `cart_order`; existing rows are lost, accepted).

## 6. API design
Server-rendered pages. All requests go to the single default entrypoint (the Django app); the browser form and links use the same origin. Routing is configured in `cart/urls.py` under the existing cart prefix (assumed `/cart/`; the Coder confirms via `reverse("cart:order_confirmation", ...)`).

- `POST <cart>/checkout/` (existing, form fields unchanged). Success: `302` to `<cart>/confirmation/BK-7K2M9QXA/`. Invalid form or declined payment: `200`, form re-rendered with errors, cart unchanged. Empty cart: `302` to the cart page (unchanged). Auth: none.
- `GET <cart>/confirmation/<order_number>/`. Auth: none, but only the session that just placed the order can view it.
  - Request: `GET /cart/confirmation/BK-7K2M9QXA/`
  - Response `200` HTML containing "Your order has been placed.", "Order number: BK-7K2M9QXA" and `<a href="/">Back to the home page</a>`.
  - Session mismatch or unknown number: `302` to `/`.

## 7. Error handling
| Case | Result |
|---|---|
| Form invalid | 200, field errors, no Order, cart kept (AC-4) |
| Payment provider fails | 200, error on `payment_method`: "Payment could not be processed. Please try again.", no Order, cart kept |
| DB error while saving order/items | transaction rolled back, 200, non-field error "We could not save your order. Please try again.", cart kept |
| Cart empty at checkout | 302 to cart with info message (unchanged) |
| Confirmation for other/unknown order number | 302 to `/` |
| Non-GET on confirmation | 405 |

## 8. Testing strategy
`orders/tests/test_orders.py` (Tester), reusing `CheckoutTestBase`/`BILLING` helpers:
- AC-1: valid post creates 1 Order (`status="completed"`, `payment_status="paid"`, unique `order_number` starting `BK-`) and N OrderItems with `bread_name`, `unit_price`, `quantity`, `line_total`; `order.total` equals the sum; a multi-quantity line (3 x 4.50 = 13.50); `same_as_billing` copies billing into delivery.
- AC-2: response redirects to the confirmation URL; following it gives 200 with the confirmation text, the order number and a link to `/`; the same URL from a different client/session redirects to `/`.
- AC-3: after success `Cart(request).count()` is 0, the session has no cart lines, and `header_count` on the cart page is 0.
- AC-4: invalid form post, and payment failure with a registered failing provider: Order and OrderItem counts are 0 and the cart session still holds the items. Also patch `OrderItem.objects.bulk_create` to raise `DatabaseError`: no Order persisted (rolled back), cart intact, error text shown.
- AC-5: place an order at 4.50, change `BreadPage.price` to 9.99 and save; `OrderItem.unit_price` stays 4.50 and `line_total` is unchanged; the admin inspect page still renders.
- Modify `cart/tests/test_checkout_payment.py` as in step 10; admin tests (`orders:index`, `orders:inspect`) must still pass.
- Run the full suite plus `makemigrations --check`.

## 9. Environment variables
None added.

## 10. Risks and mitigations
- Two models named `Order` during the change: `cart.Order` is deleted in the same change and all imports are repointed (3b search).
- Existing test expectations (redirect, flash, `lines`) break: listed for update in step 10 and 3b.
- Dropping `cart_order` loses existing rows: accepted for demo data.
- Order number collision: unique constraint plus retry.
- Double submit: the second POST finds an empty cart and redirects to the cart page, so no duplicate order.
- Charge succeeds but save fails: the visitor sees an error; the mock payment was already taken. A real provider would need refund or idempotency (out of scope).
- Confirmation URL guessing: gated by a session value.
- Probe path prefix `/cart/` is an assumption; the Coder must verify it.

## 11. Guidelines consulted
None found. Queries run (search_restricted, no domain): "order checkout payment guidelines", "UX confirmation message accessibility wording", "testing security data retention privacy personal data", "look and feel wording messages accessibility". Existing accessibility conventions from the checkout template (`role="alert"`, `th scope`) are followed by analogy.

## 11. Out of scope
Confirmation emails, order editing or cancellation by the customer, real payment provider integration, refunds, stock management, migrating existing `cart.Order` rows, customer order history pages.
