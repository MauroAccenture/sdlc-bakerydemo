# Build summary

## Summary
Added the `bakerydemo.orders` app with `Order` and `OrderItem` models. Items hold snapshots of name, unit price and line total. `checkout_view` now saves the order and its items in one `transaction.atomic()` block. It clears the session cart only after the save commits, stores the order number in the session, and redirects to a session-gated confirmation page. This pass removed the stale `Order` class from `cart/models.py`. The module is now a docstring only, so `makemigrations --check` agrees with migration `cart/0002_delete_order`.

## Files changed
| File | Action | Description |
|---|---|---|
| bakerydemo/orders/__init__.py | create | package marker |
| bakerydemo/orders/apps.py | create | `OrdersConfig` |
| bakerydemo/orders/models.py | create | `Order` (order number generation) and `OrderItem` |
| bakerydemo/orders/migrations/__init__.py | create | package marker |
| bakerydemo/orders/migrations/0001_initial.py | create | creates both tables |
| bakerydemo/settings/base.py | modify | registers `bakerydemo.orders` in INSTALLED_APPS |
| bakerydemo/cart/models.py | modify | removed old `Order`, leaving a docstring only |
| bakerydemo/cart/migrations/0002_delete_order.py | create | drops the old cart Order table |
| bakerydemo/cart/session_cart.py | modify | added `Cart.clear()` |
| bakerydemo/cart/views.py | modify | atomic save, clear cart after commit, redirect; new `order_confirmation_view` |
| bakerydemo/cart/urls.py | modify | added `order_confirmation` route |
| bakerydemo/cart/wagtail_hooks.py | modify | admin points at `orders.Order`; shows order number and status |
| bakerydemo/templates/cart/order_confirmation.html | create | confirmation page |

## Files not changed
None of the design's candidate files were edited in this pass. A search for `cart.models` found no remaining imports of the old model outside migrations.

## Unplanned file changes
None.

## New dependencies added
None.

## New environment variables required
None.

## Assumptions made
- Existing `cart_order` rows are discarded (demo data), as the design accepts.
- The runtime probe `confirmation-unknown-order-redirects-home` expects 302 but follows redirects. The service log shows the view returned 302 and the client then got `GET / 200`. The view is unchanged. The probe should not follow redirects.
- `Order.save()` retries on any `IntegrityError` up to 5 times before re-raising. The DB unique constraint is the final guard.

## Verification
After the fix, `ruff check`, `ruff format --check` and `makemigrations --check --noinput` all passed ("No changes detected"). I did not run the targeted tests in this pass.
