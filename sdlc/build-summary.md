# Build summary

## Summary
Added a relational `cart.OrderItem` snapshot model (bread name, unit price, quantity, line total) to the existing cart app. `checkout_view` now creates the `Order` and its `OrderItem`s inside `transaction.atomic()`. After the block commits it clears the purchased lines from the cart, stores `last_order_number` in the session and redirects to the new `cart:order_confirmation` view at `/cart/checkout/complete/`. That view is GET-only and shows the confirmation message, the order number and a link home. It redirects to the cart when the session holds no matching order. The migration creates the table and backfills items from `Order.lines`.

## Files changed
| File | Action | Description |
|---|---|---|
| app/bakerydemo/cart/models.py | modify | Added `OrderItem` |
| app/bakerydemo/cart/migrations/0003_orderitem.py | create | `CreateModel` plus `RunPython` backfill from `Order.lines` (noop reverse) |
| app/bakerydemo/cart/views.py | modify | Atomic creation of Order and items, cart clearing, session key, redirect to confirmation. Removed the two success messages. Added `order_confirmation_view` |
| app/bakerydemo/cart/urls.py | modify | Added `checkout/complete/` route named `order_confirmation` |
| app/bakerydemo/cart/templates/cart/order_confirmation.html | create | Confirmation page (extends `base.html`) |

## Files not changed
None. The design's test file `bakerydemo/cart/tests/test_order_placement.py` is left to the Tester.

## Unplanned file changes
Confirmed 3b candidates, updated because they asserted the old redirect, messages and cart-kept behaviour:
- app/bakerydemo/cart/tests/test_checkout.py: redirects now go to the confirmation URL. The success-message test became a confirmation test. The "cart kept" test became "cart cleared".
- app/bakerydemo/cart/tests/test_checkout_payment.py: redirects now go to the confirmation URL. The flash-message test became "confirmation page shows order number".

## New dependencies added
None.

## New environment variables required
None.

## Assumptions made
- `OrderItem` lives in the existing cart app, as the design says.
- The existing `checkout.html` lives in `bakerydemo/templates/cart/`, but the deliverable path puts the new template in `bakerydemo/cart/templates/cart/`. `APP_DIRS` is True, so it resolves.
- No applicable company guidelines were found (the restricted search returned nothing).
- Lint (ruff check and format) is clean, `makemigrations --check` reports no changes, and the 112 cart tests pass (1 expected failure, pre-existing).
