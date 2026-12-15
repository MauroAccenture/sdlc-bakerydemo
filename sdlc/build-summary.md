# Build summary

## Summary
Added the `bakerydemo.orders` app with `Order` and `OrderItem` models (price snapshots, generated `BK-` order numbers). `checkout_view` now saves the order and its items in one `transaction.atomic()` block. It clears the cart only after the save commits, stores the order number in the session and redirects to a session-gated confirmation page. The old `cart.Order` model is removed. `cart/models.py` is now docstring-only and matches migration `cart/0002_delete_order`. This fixes the earlier `makemigrations --check` failure. The admin `OrderViewSet` points at `orders.Order` and shows order number and status.

## Files changed
| file | action | description |
|---|---|---|
| bakerydemo/orders/__init__.py | create | package marker |
| bakerydemo/orders/apps.py | create | `OrdersConfig` |
| bakerydemo/orders/models.py | create | `Order`, `OrderItem`, order number generation |
| bakerydemo/orders/migrations/__init__.py | create | package marker |
| bakerydemo/orders/migrations/0001_initial.py | create | creates both tables |
| bakerydemo/settings/base.py | modify | `bakerydemo.orders` added to INSTALLED_APPS |
| bakerydemo/cart/models.py | modify | removed `Order`; docstring only (edit_file) |
| bakerydemo/cart/migrations/0002_delete_order.py | create | drops the old table |
| bakerydemo/cart/session_cart.py | modify | `Cart.clear()` |
| bakerydemo/cart/views.py | modify | atomic save, clear cart, redirect; `order_confirmation_view` |
| bakerydemo/cart/urls.py | modify | `confirmation/<str:order_number>/` route |
| bakerydemo/cart/wagtail_hooks.py | modify | imports `orders.Order`; `order_number` and `status` fields |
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
- Dropping `cart_order` loses existing rows (demo data), as the design accepts.
- The confirmation page links home with the literal `/`.

## Verification
`ruff check`, `ruff format --check`, `manage.py check` and `makemigrations --check --noinput` all pass ("No changes detected"). Guidelines: none found by the design, so no rule ids were applied.
