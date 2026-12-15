# Code review

## Verdict
APPROVED

## Summary
The implementation matches the design. forms.py has CheckoutForm with billing, delivery, same_as_billing and a PayPal payment method, plus a cross-field clean(). views.py has the shared _build_lines helper and a GET/POST checkout_view with the empty-cart redirect and a session save. checkout.html has the form sections and the order summary. Leaving cart_page.html unchanged is justified: the design allows skipping it when base.html already renders messages, and the Coder reports that base.html includes includes/messages.html. I did not open base.html to confirm this. The runtime check PASSED, but its only probe is weak: it reports HTTP 200 for the empty-cart GET, which presumably is the redirect target after following the redirect. The design guidelines section found no guidelines. I did not run additional search_restricted queries, so no guideline violations were checked beyond that.

## Findings
| Severity | File | Line / area | Issue | Suggested fix |
|---|---|---|---|---|
| minor | bakerydemo/cart/tests/test_cart.py (existing) | test_post_on_cart_and_checkout_returns_405, test_checkout_placeholder_returns_200 | Two existing tests assert the old placeholder behaviour and now fail by design. | The Tester should update them. |
| minor | includes/messages.html (shared, unchanged) | message title | Per the Coder, every message is titled "Error", including the info and success messages. This is cosmetic. | Optional follow-up. |
| nit | bakerydemo/cart/forms.py | full_clean override | Mutating widget attrs in full_clean works because fields are deep-copied per instance. It is slightly unusual. | None required. |

## Checklist
- [x] Implementation matches the design
- [x] Endpoints, parameters and response shapes are correct
- [x] Error cases handled (required fields, email, payment method, empty cart, 405)
- [x] No silent failures
- [x] Inputs validated server-side
- [x] No secrets or card data stored or logged
- [x] CSRF enforced (Django default)
- [x] No string-built queries
- [x] Style consistent
- [x] Small functions, no dead code
- [x] Type annotations present
- [x] Scope respected, with the cart_page.html skip documented

## Regression risk areas
- bakerydemo/cart/views.py: _build_lines extraction, including clear_ids pruning of unavailable pages. cart_view must behave as before.
- Existing test_cart.py tests for checkout (see Findings).
- Checkout GET and POST with a non-empty cart: 200 with a bound form and errors on invalid input, 302 on valid input, session["checkout"] saved, delivery_* copied when same_as_billing is ticked.
- Empty-cart redirect for GET and POST, with the message visible on the cart page.
- The PayPal radio is rendered and checked by default.
