# Build summary

## Summary
Added the `bakerydemo.orders` app with `Order` and `OrderItem` models (price snapshots, generated `BK-` order numbers). Checkout saves the order and its items in one transaction, clears the session cart only after the commit, stores the order number in the session and redirects to a session-gated confirmation page. The old `cart.Order` model is removed (migration `cart/0002_delete_order`) and the admin viewset now points at `orders.Order`.

On this retry, `cart/models.py` was reduced to a docstring with `edit_file()`. Earlier, the old `Order` model was still on disk, which made `makemigrations --check` report a new `cart/0003_initial`. After the fix, `makemigrations --check` reports "No changes detected", `ruff check` passes and `ruff format --check` passes.

## Files changed
| File | Action | Description |
|---|---|---|
| bakerydemo/orders/__init__.py | create | package marker |
| bakerydemo/orders/apps.py | create | OrdersConfig |
| bakerydemo/orders/models.py | create | Order, OrderItem, order number generation |
| bakerydemo/orders/migrations/__init__.py | create | package marker |
| bakerydemo/orders/migrations/0001_initial.py | create | initial migration |
| bakerydemo/settings/base.py | modify | registered bakerydemo.orders |
| bakerydemo/cart/models.py | modify | removed old Order, docstring only |
| bakerydemo/cart/migrations/0002_delete_order.py | create | drops cart Order |
| bakerydemo/cart/session_cart.py | modify | added Cart.clear() |
| bakerydemo/cart/views.py | modify | atomic save, clear after commit, redirect, confirmation view |
| bakerydemo/cart/urls.py | modify | order_confirmation route |
| bakerydemo/cart/wagtail_hooks.py | modify | uses orders.Order, shows order_number and status |
| bakerydemo/templates/cart/order_confirmation.html | create | confirmation page |

## Files not changed
None of the design's 3b candidates were edited by the Coder. Test files belong to the Tester.

## Unplanned file changes
None.

## New dependencies added
None.

## New environment variables required
None.

## Assumptions made
- The old `cart_order` rows are discarded (demo data), as in the design.
- The confirmation page links home with a literal `/`.
