# Build summary

## Summary
Added the `bakerydemo.orders` app with `Order` and `OrderItem` models (price snapshots, generated `BK-XXXXXXXX` order number). `checkout_view` now saves the order and its items in one `transaction.atomic()` block. It clears the cart only after the commit, stores the order number in the session, and redirects to a session-gated confirmation page. The old `cart.Order` model is removed (`cart/0002_delete_order`). This pass fixed the leftover `class Order` in `cart/models.py`, which made `makemigrations --check` report a pending `cart/0003_initial`.

## Files changed
| file | action | description |
|---|---|---|
| bakerydemo/orders/__init__.py | create | package marker |
| bakerydemo/orders/apps.py | create | `OrdersConfig` |
| bakerydemo/orders/models.py | create | `Order`, `OrderItem`, order number generation |
| bakerydemo/orders/migrations/__init__.py | create | package marker |
| bakerydemo/orders/migrations/0001_initial.py | create | creates both tables |
| bakerydemo/settings/base.py | modify | `bakerydemo.orders` in INSTALLED_APPS |
| bakerydemo/cart/models.py | modify | removed `Order` (module now only a docstring), via edit_file |
| bakerydemo/cart/migrations/0002_delete_order.py | create | drops old cart Order |
| bakerydemo/cart/session_cart.py | modify | `Cart.clear()` |
| bakerydemo/cart/views.py | modify | atomic save, cart clear after commit, redirect, `order_confirmation_view` |
| bakerydemo/cart/urls.py | modify | `confirmation/<str:order_number>/` route |
| bakerydemo/cart/wagtail_hooks.py | modify | admin viewset uses `orders.Order` |
| bakerydemo/templates/cart/order_confirmation.html | create | confirmation page |

## Files not changed
None of the design's non-test files were skipped. Test files are left to the Tester.

## Unplanned file changes
None.

## New dependencies added
None.

## New environment variables required
None.

## Assumptions made
- The cart app is mounted under `/cart/`. This is confirmed by the `cart:order_confirmation` route.
- Existing `cart.Order` rows are dropped, as the design accepts.
- The confirmation view redirects to `/` when the session does not match. That includes unknown order numbers such as `BK-NOSUCH99`. The runtime probe expecting 302 on `GET /cart/confirmation/BK-NOSUCH99/` got HTTP 200 only because it followed the redirect to `/`. I did not change code for this. The probe should not follow redirects, or should expect the final 200 on `/`.

## Verification
`ruff check`, `ruff format --check`, `manage.py check` and `makemigrations --check` are clean. The targeted tests for `bakerydemo.cart` and `bakerydemo.orders` pass: 106 tests, OK with one expected failure.
