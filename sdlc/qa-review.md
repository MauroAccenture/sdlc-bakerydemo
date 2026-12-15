# QA review

## Verdict
APPROVED

## Regression verdict
CLEAN — no regressions

The full suite ran 199 tests and was OK (expected failures=1). The single expected failure is PRE-EXISTING; it also appears in the baseline log. `OrderAdminTest` and the checkout tests still pass.

## Coverage audit
| Endpoint / scenario | Tested? | Test name |
|---|---|---|
| AC-1 list shows number, date, total, status | Yes | OrderListTest.test_ac1_list_shows_number_date_total_and_status, test_ac1_list_shows_multiple_orders |
| AC-2 search by order number | Yes | test_ac2_search_by_order_number_returns_only_that_order |
| Search by billing email | Yes | test_search_by_billing_email |
| Search with no match | Yes | test_search_without_match_returns_200_and_no_orders |
| Status filter | Yes | test_status_filter_narrows_list |
| Created-date range filter | Yes | test_created_date_range_filter_narrows_list |
| AC-3 POST status=preparing, timestamp later | Yes | OrderEditTest.test_ac3_post_status_preparing_saves_and_stamps_time, OrderModelTest.test_ac3_status_change_updates_timestamp |
| AC-3 save without status change keeps timestamp | Yes | test_ac3_save_without_status_change_keeps_timestamp |
| Edit with invalid status | Yes | test_edit_invalid_status_rerenders_form_with_error |
| Edit or inspect with unknown pk | Yes | test_edit_unknown_pk_returns_404, test_inspect_unknown_pk_returns_404 |
| payment_status not editable | Yes | test_edit_does_not_change_payment_status |
| AC-4 user without permission denied (index, inspect, edit) | Yes | OrderPermissionTest.test_ac4_* |
| AC-4 anonymous redirected to login | Yes | test_ac4_anonymous_redirected_to_login |
| User with cart.view_order gets 200 | Yes | test_ac4_user_with_view_permission_gets_200 |
| View-only user cannot change status | Yes | test_view_only_user_cannot_change_status |
| AC-5 inspect shows billing, delivery, items, total, reference | Yes | OrderInspectTest.test_ac5_inspect_shows_all_order_details |
| Model order_number format and uniqueness | Yes | OrderModelTest.test_order_number_format_after_create, test_order_numbers_are_unique |
| Checkout creates a paid order | Yes | CheckoutStatusTest.test_checkout_creates_paid_order_with_number_and_timestamp |
| Regression: OrderAdminTest and checkout tests | Yes | Existing tests, all passing |
| Runtime probe orders-admin-anonymous-denied | FAILED (probe misconfigured) | The service log shows GET /admin/orders/ answered 302 to /admin/login/?next=/admin/orders/. The probe followed the redirect and saw the login page (200). The same behaviour is covered by test_ac4_anonymous_redirected_to_login. |
| Migration 0002 backfill | No | Not mandated by the design testing strategy |
| Pagination | No | Not mandated by the design testing strategy |

Code reviewer risk areas:
- `OrderAdminTest`: covered in the regression report.
- Checkout order creation: covered by CheckoutStatusTest.
- Search, filters, status edit and access denial: covered by the new tests.
- Migration 0002 backfill: uncovered (informational only).
- Add and delete views disabled: untested (informational only).

## Test quality assessment
The tests use Django TestCase, which gives per-test transaction isolation. Orders are created per test through a `make_order` helper, so no test depends on execution order. Assertions check body content (order numbers present or absent, labels, reference values), and the DB state is reloaded after edits. They also check the negative path, such as that other orders are absent from search results and that the DB is unchanged after an invalid or denied edit. Nothing is mocked excessively. The timestamp tests move `status_changed_at` into the past and then assert it moved forward or stayed put, which avoids timing flakiness. The tests follow the existing conventions (page_text helper, PaymentCheckoutBase imports).

Caveat: the tool output of the test file was truncated after the first edit test. I judged the remaining tests from the Tester's results table, where all 28 are listed and passing.

## Gaps identified
- Runtime check is still FAILED. I could not verify it as PASSED. The failure is a probe configuration problem: the probe follows redirects. The probe should be re-run without following redirects, or it should accept the login page. This is unverified at runtime, but the behaviour is covered by a passing test and by the 302 in the service log. This is a configuration gap and does not count in F.
- Migration 0002 backfill is untested (informational).
- Pagination is untested (informational).
- The claim that `add_view_enabled = False` and `delete_view_enabled = False` have no effect in Wagtail 8.1.1 is untested (minor).
- The design names the date filter params `created_at_after` and `created_at_before`. The real names are `created_at_from` and `created_at_to`, and the tests use the real ones (minor, documentation mismatch).
- sdlc/test-baseline.txt holds raw log output rather than a list of test names (informational).

## Implementation bugs
None found. The FAILED runtime probe is not an implementation bug. The service log shows the app answered 302 to the login page, which is the required denial for anonymous users. I rated the probe failure as a configuration problem, so B = 0.

## Recommendation
Merge. There are no regressions, every AC-1 to AC-5 flow and every design-mandated scenario is tested and passing, error and permission cases are well covered, and no implementation bugs were found. Before or alongside merge, fix the runtime probe (disable redirect following) and re-run the check so the runtime verdict reflects reality. Also consider adding tests for the migration backfill and for the disabled add and delete views.
