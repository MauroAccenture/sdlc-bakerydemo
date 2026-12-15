# QA review

## Verdict
APPROVED

## Regression verdict
CLEAN — no regressions

The Tester ran 171 tests: 170 passed, 0 failed, and 1 expected failure that was already in the baseline of 145 tests. test_checkout and test_cart are green. sdlc/test-baseline.txt holds only a logged traceback (decimal.InvalidOperation), not a FAIL line.

## Coverage audit
| Endpoint / scenario | Tested? | Test name |
|---|---|---|
| AC-1: mock provider called once on a valid PayPal POST | Yes | test_ac1_valid_paypal_post_calls_mock_provider_once |
| AC-1: no network (checkout) | Yes | test_ac1_no_network_connection_needed_for_checkout |
| AC-1: no network (provider) | Yes | test_ac1_charge_makes_no_network_connection |
| AC-2: one paid Order, MOCK-PAYPAL- reference, total 4.50, provider paypal | Yes | test_ac2_valid_post_creates_one_paid_order_with_reference |
| AC-3: registry returns and lists a second provider | Yes | test_ac3_registered_fake_provider_is_returned_and_listed |
| AC-3: checkout uses the fake provider with no view change | Yes | test_ac3_fake_provider_used_by_checkout_without_view_changes |
| AC-3: GET checkout shows value="fake" | Yes | test_ac3_get_checkout_lists_registered_fake_provider |
| AC-3: mock not called when fake is chosen | Yes | test_ac3_fake_provider_does_not_call_mock_paypal |
| AC-4: admin index shows "PayPal (mock)" | Yes | test_ac4_admin_index_shows_paypal_mock_label |
| AC-4: admin inspect shows "PayPal (mock)" | Yes | test_ac4_admin_inspect_shows_paypal_mock_label |
| Admin requires login | Yes | test_admin_orders_require_login |
| Error: provider failure gives 200, no Order, no session, error message | Yes | test_failed_payment_rerenders_with_error_and_no_order |
| Error: invalid form (unknown method "card") creates no Order | Yes | test_invalid_form_creates_no_order |
| Error: blank form creates no Order | Yes | test_blank_form_creates_no_order |
| Error: empty cart creates no Order | Yes | test_empty_cart_creates_no_order |
| Error: unknown provider key raises UnknownProviderError (registry) | Yes | test_unknown_provider_raises_error |
| Unknown provider through the view (500 path) | No | Design says it cannot happen, because the form validates against the registry. |
| Session and flash message kept on success | Yes | test_session_checkout_saved_on_success, test_success_flash_message_shows_label_and_reference |
| Interface is abstract and result is immutable | Yes | test_provider_interface_is_abstract, test_payment_result_is_immutable |
| Existing checkout and cart tests | Yes | Regression report: all pass |
| Runtime check | PASSED | The app starts and serves HTTP 200. Checkout and admin were not exercised at runtime. Probes are empty by design, so AC coverage is by tests only. |

## Test quality assessment
The tests assert on body content and database state, not only on status codes. They check Order fields, the flash text, form errors, session contents and the admin page text. The registry is snapshotted and restored through addCleanup in both test modules, so tests do not depend on order, and one test checks that the registry is clean. The mocks are sensible: network access is blocked at socket.connect, a patch of the mock provider's charge is used to count calls, and real fake providers drive the AC-3 path through the real view. The admin tests use a real superuser and the real viewset URLs. No flakiness is visible.

## Gaps identified
- Informational: the Order admin add and edit views, and Order.__str__, are not tested.
- Informational: the code reviewer's minor finding that add_view_enabled should be False is not tested.
- Informational: the UnknownProviderError 500 path through the view is not tested. The design says it is unreachable.
- Informational: checkout and admin were not exercised at runtime. The runtime check only proved that the app starts, so this is unverified beyond the test runner.
- Informational: every code-reviewer regression risk is covered, in the Test cases or Regression report tables. That includes the form choices, the session and flash on success, the failure branch, AC-1 to AC-4, and migration 0001, which was applied by the test database and the runtime migrate step.

## Implementation bugs
None found.

## Recommendation
Merge. There are no regressions, every acceptance criterion has direct tests, and the documented error cases are covered at about 4 of 5, or more (80% or higher). The only error case without a test is the unreachable unknown-provider path through the view. The gaps are informational, and the runtime verification of checkout and admin is a noted limitation.
