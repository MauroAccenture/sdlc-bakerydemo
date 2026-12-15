# Technical design: Place order, confirmation message and cart clearing

## 1. Overview
A valid checkout already creates a `cart.Order` (JSON `lines`) and redirects back to the checkout page (`checkout_view`, read). This feature adds:
- a relational `OrderItem` model (bread name and unit price snapshot, quantity, line total),
- cart clearing after the order is saved,
- a confirmation page with a message, the order number and a link home.

Assumption (deviation from the intent's "new app, for example"): the intent says "for example `bakerydemo/orders/`". `cart.Order` already exists (model read) with `order_number`, `status`, billing/delivery, payment fields, a Wagtail admin viewset and tests. A second `Order` model would duplicate it and break the admin. So `OrderItem` is added to the existing `cart` app. No new app and no new Order model.

## 2. Architecture changes
- New model `cart.OrderItem` (FK to `Order`, `related_name="items"`). It holds snapshot fields only and has no FK to `BreadPage`, so later price changes or page deletion do not alter it.
- `checkout_view`: after a successful charge, inside `transaction.atomic()`, create the `Order` and its `OrderItem`s. Only after the block commits, empty the cart with the existing `Cart.clear_ids(...)`.
- Store the order number in the session key `last_order_number` and redirect to the new confirmation view. The confirmation page is shown only for the order number held in that session key, so no order data leaks through URL guessing.
- The JSON `Order.lines` snapshot stays. The admin `items_display` and its tests depend on it, and it is written in the same transaction.
- The header cart count comes from the `cart_count` tag reading the session cart (search hit), so an empty cart shows 0 with no template change.

## 3. Files to create or modify
| File | Action | Purpose |
|---|---|---|
| bakerydemo/cart/models.py | MODIFY | Add `OrderItem` (file read; only Order exists) |
| bakerydemo/cart/migrations/0003_orderitem.py | CREATE | Create `OrderItem` table plus RunPython backfill from `Order.lines`. Coder: generate with `makemigrations` and keep the next free number |
| bakerydemo/cart/views.py | MODIFY | `checkout_view` (read) creates the Order but never clears the cart and redirects back to checkout. Add atomic creation of items, cart clearing and the redirect. Add `order_confirmation_view` |
| bakerydemo/cart/urls.py | MODIFY | Add the `checkout/complete/` route (urls.py seen; the cart app is mounted at `/cart/` in bakerydemo/urls.py) |
| bakerydemo/cart/templates/cart/order_confirmation.html | CREATE | Confirmation page. Template dir assumed from `cart/checkout.html` being rendered. Coder to place it next to checkout.html and extend the same base template as that file |
| bakerydemo/cart/tests/test_order_placement.py | CREATE | Tests for AC-1 to AC-5 (Tester) |

### 3b. Candidates to confirm
- Existing tests under `bakerydemo/cart/tests/` (e.g. `test_checkout_payment.py`). Search for `cart:checkout` combined with `assertRedirects`/`status_code, 302` after a valid POST, or for the text `Your checkout details have been saved` / `Payment received via`. If they assert the old redirect or messages, update them to the new behaviour.

## 4. Implementation plan
1. `models.py`: add

```python
class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    bread_name = models.CharField(max_length=255)
    unit_price = models.DecimalField(max_digits=8, decimal_places=2)
    quantity = models.PositiveIntegerField()
    line_total = models.DecimalField(max_digits=10, decimal_places=2)
    class Meta: ordering = ["pk"]
    def __str__(self): return f"{self.quantity} x {self.bread_name}"
```

2. Migration `0003`: `CreateModel`, then `RunPython` (reverse is noop). For every existing Order whose `lines` is a list of dicts and that has no items, create `OrderItem`s from `title`, `unit_price`, `quantity` and `line_total` (cast with Decimal, skip malformed rows).
3. `views.py`, success branch of `checkout_view`:
   - `with transaction.atomic():`
     - `order = Order.objects.create(...)` with the same arguments as today (status and `payment_status` logic unchanged).
     - `OrderItem.objects.bulk_create([OrderItem(order=order, bread_name=line["page"].title, unit_price=line["unit_price"], quantity=line["quantity"], line_total=line["line_total"]) for line in lines])`.
   - After the block: `Cart(request).clear_ids([line["page"].pk for line in lines])`.
   - `request.session["checkout"] = cleaned` (kept as today).
   - `request.session["last_order_number"] = order.order_number`.
   - Remove the two `messages.success` calls and redirect to `reverse("cart:order_confirmation")`.
   - Any exception in the atomic block propagates, nothing is committed and the cart is untouched. Do not catch it.
   - Payment failure and form errors: unchanged (re-render with errors, no Order, cart intact).
4. Add `order_confirmation_view` (`@require_GET`). Read `number = request.session.get("last_order_number")`. If it is missing or no `Order` has that `order_number`, redirect to `cart:cart`. Otherwise render `cart/order_confirmation.html` with `{"order": order}`. Do not delete the session key, so a refresh still works.
5. `urls.py`: `path("checkout/complete/", views.order_confirmation_view, name="order_confirmation")`.
6. Template: heading "Thank you for your order", a paragraph "Your order has been placed." with `role="status"`, the order number as `{{ order.order_number }}` (e.g. "Order number: BK-000012"), and a link `<a href="/">Back to the home page</a>`.

## 5. Data model changes
Table `cart_orderitem`: `id` bigint PK, `order_id` FK to `cart_order` ON DELETE CASCADE, `bread_name` varchar(255), `unit_price` numeric(8,2), `quantity` integer >= 0, `line_total` numeric(10,2). No changes to `cart_order`.

## 6. API design
Server-rendered views, all on the default entrypoint (Django, mounted at `/cart/` via `bakerydemo/urls.py`). Browser requests hit it directly; no client-side API call is added.

- `POST /cart/checkout/` (existing form post). Success: 302 to `/cart/checkout/complete/`. Invalid form or payment failure: 200 with the form and errors. Empty cart: 302 to `/cart/`.
  - Example request: `billing_first_name=Ann&billing_last_name=Lee&billing_email=ann@example.com&billing_address_line1=1 Main St&billing_city=Rome&billing_postal_code=00100&billing_country=Italy&same_as_billing=on&payment_method=paypal`
  - Response: `302 Location: /cart/checkout/complete/`
- `GET /cart/checkout/complete/`: 200 HTML containing the confirmation message, `BK-000012` and a link to `/`. Without a matching `last_order_number` in the session: 302 to `/cart/`.
- Auth: none (anonymous session visitors), as for the rest of the cart.

## 7. Error handling
| Case | Result |
|---|---|
| Form validation error | 200, re-rendered form with field errors; no Order, cart kept |
| Payment failure | 200, error on `payment_method` ("Payment could not be processed. Please try again."); no Order, cart kept |
| DB error while saving Order/items | Transaction rolled back, 500 via the Django handler; cart not cleared |
| Empty cart on checkout | 302 to `/cart/` with an info message (unchanged) |
| Confirmation without a matching session order | 302 to `/cart/` |
| Wrong method on the confirmation URL | 405 |

## 8. Testing strategy
`cart/tests/test_order_placement.py` (reuse the fixtures and helpers of `test_cart.py`: `header_count`, `page_text`, a priced BreadPage):
- AC-1: a valid POST creates 1 Order and N OrderItems; `unit_price`, `quantity` and `line_total` match the cart; `Order.total` equals the sum.
- AC-2: follow the redirect; the page contains the confirmation text, `order.order_number` and a link with `href="/"`.
- AC-3: after the order, GET the cart page and the home page; `header_count == 0` and the session cart is empty.
- AC-4: (a) invalid form: no Order, cart intact. (b) payment failure (patch the provider's `charge` to return `success=False`): no Order or OrderItem exists, and the cart still holds its items. (c) `OrderItem.objects.bulk_create` patched to raise: no Order persisted and the cart intact.
- AC-5: place an order, then change `BreadPage.price` and save. The OrderItem `unit_price` is unchanged, and the Order's `lines` JSON is unchanged.
- The confirmation URL redirects to the cart when the session has no order.
- Run the existing cart tests and update those listed in 3b.

## 9. Environment variables
None.

## 10. Risks and mitigations
- Old tests assert the previous redirect and messages: listed in 3b, to be updated.
- Order number is assigned after the first `save()` (see `Order.save`); `create()` returns with `order.order_number` set, so it is never empty at redirect time.
- Cart is emptied after commit; if clearing fails the order exists but the cart remains. Accepted, the failure is rare and visible.
- Double submit could create two orders: out of scope.

## 11. Guidelines consulted
None found. Queries run (search_restricted, no domain): "order checkout payment guidelines", "UX confirmation messages accessibility wording", "testing security naming standards", "look and feel confirmation page". Existing project convention applied: accessible form/status markup (`aria-*`, as seen in `CheckoutForm.full_clean`).

## 11. Out of scope
Confirmation emails, order editing or cancellation by the customer, showing OrderItem rows in the Wagtail admin (the JSON `items_display` is kept), double-submit protection, a separate `orders` app.
