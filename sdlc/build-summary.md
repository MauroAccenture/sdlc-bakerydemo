# Build summary

## Summary
Added the `bakerydemo.orders` app with `Order` and `OrderItem` models (price snapshots, generated `BK-` order numbers). `checkout_view` now saves the order and its items in one `transaction.atomic()` block. It calls `Cart.clear()` only after the commit, stores the order number in the session and redirects to a session-gated confirmation page. The old `cart.Order` model was removed with the `cart/0002_delete_order` migration, and the Wagtail admin `OrderViewSet` now points at `orders.Order`. `cart/models.py` was edited with a targeted `edit_file` replacement (the previous full rewrite was reverted).

The last verification gave these results:
- `ruff check` and `ruff format --check` passed.
- `makemigrations --check` reported no changes.
- The targeted tests for `bakerydemo.cart` and `bakerydemo.orders` ran 106 tests and passed (1 expected failure).

The earlier makemigrations failure ("Create model Order" in cart 0003) happened because the pipeline had restored `cart/models.py` while migration 0002 existed. Removing the model again fixed it.

## Files changed
| file | action | description |
|---|---|---|
| bakerydemo/orders/__init__.py | create | package marker |
| bakerydemo/orders/apps.py | create | `OrdersConfig` |
| bakerydemo/orders/models.py | create | `Order`, `OrderItem`, order number generation |
| bakerydemo/orders/migrations/__init__.py | create | package marker |
| bakerydemo/orders/migrations/0001_initial.py | create | creates both tables |
| bakerydemo/settings/base.py | modify | registers `bakerydemo.orders` |
| bakerydemo/cart/models.py | modify | removed `Order`, module docstring only |
| bakerydemo/cart/migrations/0002_delete_order.py | create | drops the old table |
| bakerydemo/cart/session_cart.py | modify | added `Cart.clear()` |
| bakerydemo/cart/views.py | modify | atomic save, clear after commit, redirect, `order_confirmation_view` |
| bakerydemo/cart/urls.py | modify | added `order_confirmation` route |
| bakerydemo/cart/wagtail_hooks.py | modify | imports `Order` from orders, shows order number and status |
| bakerydemo/templates/cart/order_confirmation.html | create | confirmation page |

## Files not changed
None. Test files are left to the Tester agent.

## Unplanned file changes
None.

## New dependencies added
None.

## New environment variables required
None.

## Assumptions made
- The old `cart_order` data is dropped (demo data).
- The runtime-check failure on `/cart/confirmation/BK-NOSUCH99/` looks like a probe that followed the redirect. The application returns 302 for an unknown order, as the service log shows. It needs a re-run with redirects not followed.
- The guideline search found no applicable documents, per design section 11.
