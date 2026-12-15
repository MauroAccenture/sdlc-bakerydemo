# Build summary

## Summary
Replaced the placeholder `cart:checkout` view with a server-validated `CheckoutForm` (billing, delivery with "same as billing", PayPal payment method) and an order summary. The cart line computation was extracted to `_build_lines(cart)` and reused by the cart and checkout views. An empty cart redirects to the cart page with an info message. Valid POSTs store the cleaned data in `session["checkout"]` and redirect back to checkout with a success message.

## Files changed
| file | action | description |
|---|---|---|
| bakerydemo/cart/forms.py | create | `CheckoutForm`, `PAYMENT_METHODS`, cross-field `clean()` copying billing to delivery or requiring delivery fields, aria-describedby/aria-invalid on invalid fields |
| bakerydemo/cart/views.py | modify | `_build_lines` helper; `checkout_view` handles GET/POST, empty-cart redirect, session save |
| bakerydemo/templates/cart/checkout.html | modify | form with Billing/Delivery/Payment method fieldsets plus order summary |

## Files not changed
- bakerydemo/templates/cart/cart_page.html: the design says to skip when `base.html` already renders messages. `base.html` has `{% block messages %}{% include "includes/messages.html" %}{% endblock %}` and `cart_page.html` only overrides `content`, so the empty-cart message is already shown. Adding a second list would duplicate it.
- bakerydemo/cart/tests/test_checkout.py: test file, belongs to the Tester.
- No cart stylesheet was found, so no styles were added.

## Unplanned file changes
None.

## New dependencies added
None.

## New environment variables required
None.

## Assumptions made
- `includes/messages.html` titles every message "Error", which is cosmetically off for info and success messages. It is a shared template and out of scope, so I left it.
- Targeted run of `bakerydemo.cart` tests: 2 failures in the existing `test_cart.py`: `test_post_on_cart_and_checkout_returns_405` (checkout POST is now allowed by design) and `test_checkout_placeholder_returns_200` (an empty cart now redirects by design). They assert the old placeholder behaviour. I did not edit tests; the Tester should update them.
- Lint gate (`ruff check`, `ruff format --check`, `manage.py check`, `makemigrations --check`) is clean.
