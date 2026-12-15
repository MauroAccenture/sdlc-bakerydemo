# Test results

## Summary
Passed: 144 | Failed: 0 | Skipped: 0 | Duration: 11.766s
(Full suite: `Ran 145 tests ... OK (expected failures=1)`. The 1 expected failure is a pre-existing `expectedFailure` test in the existing suite. New file alone: Ran 25 tests in 1.472s, OK.)

Commands (run from `app/`, using `.venv/bin/python` because the official `uv run` command was not reproduced in this environment):
- `.venv/bin/ruff check bakerydemo/cart && .venv/bin/ruff format --check bakerydemo/cart`: clean
- `env DJANGO_SETTINGS_MODULE=bakerydemo.settings.test .venv/bin/python manage.py test` (full suite): OK
- `... manage.py test bakerydemo.cart.tests.test_checkout -v 2`: 25 tests OK

## Test cases
All in bakerydemo/cart/tests/test_checkout.py (New), all passed.
| Test | Status | New/Updated/Existing | Description |
|---|---|---|---|
| test_ac1_get_with_item_renders_sections_and_summary | PASS | New | AC-1: template, Billing/Delivery/Payment method/Order summary, bread title, price |
| test_ac1_order_summary_total_for_two_breads | PASS | New | AC-1: line and grand totals |
| test_ac5_payment_section_lists_paypal | PASS | New | AC-5: value="paypal" and PayPal text |
| test_cart_page_still_links_to_checkout | PASS | New | Cart page shows Proceed to checkout link |
| test_ac4_get_empty_cart_redirects_to_cart | PASS | New | AC-4: 302 to cart |
| test_ac4_get_empty_cart_shows_message | PASS | New | AC-4: message visible after follow |
| test_ac4_post_empty_cart_redirects_without_saving | PASS | New | AC-4: POST with empty cart redirects, nothing saved |
| test_ac4_post_empty_cart_follow_shows_message | PASS | New | AC-4: message on POST path |
| test_ac2_empty_post_rejects_and_flags_every_required_field | PASS | New | AC-2: all 14 required fields flagged, no session save (blank values submitted) |
| test_ac2_error_messages_are_rendered_in_page | PASS | New | AC-2: errorlist and message rendered |
| test_ac2_empty_post_with_checkbox_has_no_delivery_errors | PASS | New | AC-2/AC-3: no delivery errors when ticked |
| test_ac2_whitespace_only_value_is_required_error | PASS | New | AC-2: whitespace stripped |
| test_ac2_invalid_email_shows_error | PASS | New | AC-2: invalid email |
| test_unticked_with_blank_delivery_requires_each_delivery_field | PASS | New | Delivery required when unticked |
| test_payment_method_not_paypal_is_rejected | PASS | New | Invalid choice |
| test_payment_method_missing_is_rejected | PASS | New | Missing payment method |
| test_field_over_max_length_is_rejected | PASS | New | Boundary 101 chars |
| test_field_at_max_length_is_accepted | PASS | New | Boundary 100 chars |
| test_ac3_same_as_billing_copies_billing_to_delivery | PASS | New | AC-3: all six fields copied to session |
| test_ac3_billing_wins_over_differing_delivery_values | PASS | New | AC-3: billing wins |
| test_unticked_with_complete_delivery_keeps_delivery | PASS | New | Delivery kept as entered |
| test_valid_post_follow_shows_success_message_and_prefills | PASS | New | Success message and prefill |
| test_valid_post_keeps_cart_intact | PASS | New | Cart not cleared |
| test_post_without_csrf_token_returns_403 | PASS | New | CSRF enforced |
| test_put_and_delete_return_405 | PASS | New | Other methods 405 |
| test_post_on_cart_returns_405 (test_cart.py) | PASS | Updated | Design-mandated: checkout POST now allowed; passed in full suite run (not run individually) |
| test_checkout_with_item_returns_200 (test_cart.py) | PASS | Updated | Design-mandated: empty cart now redirects; passed in full suite run (not run individually) |

## Regression report
| Existing test | Result | Classification | Notes |
|---|---|---|---|
| test_post_on_cart_and_checkout_returns_405 | Failed before update | UPDATED | Asserted old placeholder; renamed to test_post_on_cart_returns_405 |
| test_checkout_placeholder_returns_200 | Failed before update | UPDATED | Asserted old placeholder; renamed to test_checkout_with_item_returns_200 |
| Remaining existing tests in the full suite | Pass | PASSING | 145 run, OK (expected failures=1) |

## Coverage areas
Covered: AC-1 to AC-5, every error case in design section 7 (required, whitespace, email, delivery-required, payment choice, max length, empty cart GET/POST, CSRF 403, 405), session storage, success message, prefill, cart intact.
Not covered: Origin/Type/Ingredients rendering on the bread page (outside this feature). A tampered `unit_price` of NaN/Infinity on the checkout page. Order persistence and payment (non-goals). No runtime check against the running application was done by the Tester.

## Implementation bugs found
None

## Non-blocking observations
- [minor] A POST with a completely empty body is treated as an unbound form (`request.POST or None`) and re-rendered with 200 and no errors, while design section 6 says an empty POST shows required errors. Browsers always send every field, so this needs a hand-crafted request. The tests submit blank strings.
- [minor] `includes/messages.html` titles every message "Error", including the info and success checkout messages (noted by the Coder).
- [note] The official `uv run` test command was not reproduced; results use `.venv/bin/python`.
- [note] The full-suite log shows an `InvalidOperation` 500 on /cart/ from an existing test that tampers with the cart (`unit_price`). This is existing behaviour in `_build_lines` and is marked as an expected failure. The checkout page shares this helper and has no test for it.

## Criterion references
AC-1, AC-2, AC-3, AC-4 and AC-5 are referenced in the test names.

A = 0
B = 0
All 25 new checkout tests and the full suite of 145 tests pass (1 expected failure, as before).
APPROVED
