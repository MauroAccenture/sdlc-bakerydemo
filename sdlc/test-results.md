# Test results

## Summary
Passed: 170 | Failed: 0 | Skipped: 0 | Duration: 13.571s
(Runner: `env DJANGO_SETTINGS_MODULE=bakerydemo.settings.test uv run python manage.py test` from `app/`. Output: `Ran 171 tests in 13.571s`, `OK (expected failures=1)`. The 1 expected failure is pre-existing and was already in the baseline run of 145 tests. 26 tests are new.)

Build and lint gates (run with `uv run`): `ruff check .` passed, `ruff format --check .` reported 69 files already formatted, `makemigrations --check --noinput` reported no changes.

## Test cases
All 26 tests below were executed and passed (`ok` in the verbose runner output).

| Test | Status | New/Updated/Existing | Description |
|---|---|---|---|
| payments.tests.test_payments.MockPayPalProviderTest.test_mock_charge_returns_paid_success_with_mock_reference | PASS | New | success, status paid, reference starts MOCK-PAYPAL-, provider_key paypal |
| ...MockPayPalProviderTest.test_mock_charge_references_are_unique | PASS | New | two charges give different references |
| ...MockPayPalProviderTest.test_mock_provider_key_and_label | PASS | New | registry returns MockPayPalProvider with label "PayPal (mock)" |
| ...MockPayPalProviderTest.test_ac1_charge_makes_no_network_connection | PASS | New | AC-1: charge succeeds with socket.connect patched to raise |
| ...MockPayPalProviderTest.test_payment_result_is_immutable | PASS | New | frozen dataclass |
| ...MockPayPalProviderTest.test_provider_interface_is_abstract | PASS | New | PaymentProvider() raises TypeError |
| ...RegistryTest.test_paypal_is_registered_by_default | PASS | New | paypal in provider_choices |
| ...RegistryTest.test_ac3_registered_fake_provider_is_returned_and_listed | PASS | New | AC-3: fake provider registered, returned and listed |
| ...RegistryTest.test_register_provider_returns_the_class | PASS | New | decorator returns the class |
| ...RegistryTest.test_unknown_provider_raises_error | PASS | New | UnknownProviderError for unknown key |
| ...RegistryTest.test_registry_is_clean_in_a_fresh_test | PASS | New | registry restored between tests (isolation) |
| cart.tests.test_checkout_payment.MockPayPalCheckoutTest.test_ac1_valid_paypal_post_calls_mock_provider_once | PASS | New | AC-1: charge called once, 302 |
| ...MockPayPalCheckoutTest.test_ac1_no_network_connection_needed_for_checkout | PASS | New | AC-1: checkout redirects with socket.connect patched to raise |
| ...MockPayPalCheckoutTest.test_ac2_valid_post_creates_one_paid_order_with_reference | PASS | New | AC-2: one Order, paid, MOCK-PAYPAL- reference, total 4.50, provider paypal, label, email, lines |
| ...MockPayPalCheckoutTest.test_success_flash_message_shows_label_and_reference | PASS | New | flash message shows label and reference |
| ...MockPayPalCheckoutTest.test_session_checkout_saved_on_success | PASS | New | session "checkout" set on success |
| ...NoOrderTest.test_invalid_form_creates_no_order | PASS | New | unknown method "card": 200, no Order |
| ...NoOrderTest.test_empty_cart_creates_no_order | PASS | New | empty cart: redirect, no Order |
| ...NoOrderTest.test_blank_form_creates_no_order | PASS | New | blank form: no Order |
| ...SecondProviderCheckoutTest.test_ac3_get_checkout_lists_registered_fake_provider | PASS | New | AC-3: GET checkout shows value="fake" |
| ...SecondProviderCheckoutTest.test_ac3_fake_provider_used_by_checkout_without_view_changes | PASS | New | AC-3: Order uses the fake provider, reference, label |
| ...SecondProviderCheckoutTest.test_ac3_fake_provider_does_not_call_mock_paypal | PASS | New | AC-3: mock charge not called |
| ...SecondProviderCheckoutTest.test_failed_payment_rerenders_with_error_and_no_order | PASS | New | success=False: 200, no Order, no session, error message shown |
| ...OrderAdminTest.test_ac4_admin_index_shows_paypal_mock_label | PASS | New | AC-4: admin list shows "PayPal (mock)" and the reference |
| ...OrderAdminTest.test_ac4_admin_inspect_shows_paypal_mock_label | PASS | New | AC-4: inspect page shows "PayPal (mock)" |
| ...OrderAdminTest.test_admin_orders_require_login | PASS | New | anonymous user is redirected to login |

## Regression report
| Existing test | Result | Classification | Notes |
|---|---|---|---|
| bakerydemo.cart.tests.test_checkout (all) | PASS | PASSING | untouched, green with the dynamic payment choices |
| bakerydemo.cart.tests.test_cart (all) | PASS | PASSING | untouched, green |
| Rest of the suite (145 tests before this feature's tests) | PASS | PASSING | 1 expected failure, present before the change |

## Coverage areas
Covered: provider interface (abstract, immutable result), registry (default, register, unknown key, decorator), mock provider (reference format and uniqueness, no network), checkout success path, Order contents, flash message, session, failure path, no Order on invalid form, empty cart or blank form, second provider with no view change (AC-3), admin index and inspect (AC-4) and login requirement.

Not covered: Order admin edit and create views, a real browser, the `UnknownProviderError` 500 path (design says it cannot happen), and the Order model `__str__`.

AC mapping: AC-1, AC-2, AC-3 and AC-4 are each referenced by test names above.

## Implementation bugs found
None

## Non-blocking observations
- [note] No runtime probes exist (`sdlc/probes.json` is empty by design), so nothing was verified against the running app at http://127.0.0.1:8100. Results come from the Django test runner, which applied migration 0001 on the test database only.
- [note] The baseline file only holds a logged traceback (`decimal.InvalidOperation` from a test of a tampered cart price). It is not a FAIL line, and the baseline run was OK. A tampered `unit_price` of NaN or Infinity is not tested here, because it is cart behaviour outside this feature.
- [note] Test commands were run with `uv run`, the official command, and passed.
