# QA review

## Verdict
REJECTED

## Regression verdict
CLEAN — no regressions. The full suite ran 199 tests with no failures. The only non-pass is the 1 expected failure, which is in the baseline (PRE-EXISTING) and excluded. `OrderAdminTest` and the checkout tests pass.

## Coverage audit
| Endpoint / scenario | Tested? | Test name |
|---|---|---|
| AC-1 list shows number, date, total, status | Yes | OrderListTest.test_ac1_list_shows_number_date_total_and_status, test_ac1_list_shows_multiple_orders |
| AC-2 search by order number returns only that order | Yes | test_ac2_search_by_order_number_returns_only_that_order |
| Search by billing email | Yes | test_search_by_billing_email |
| Search with no match | Yes | test_search_without_match_returns_200_and_no_orders |
| Filter by status | Yes | test_status_filter_narrows_list |
| Filter by created date range | Yes | test_created_date_range_filter_narrows_list (uses created_at_from/to, the real widget names) |
| AC-3 POST status=preparing saves and stamps time | Yes | OrderEditTest.test_ac3_post_status_preparing_saves_and_stamps_time, OrderModelTest.test_ac3_status_change_updates_timestamp |
| AC-3 save without status change keeps timestamp | Yes | test_ac3_save_without_status_change_keeps_timestamp |
| Edit with invalid status | Yes | test_edit_invalid_status_rerenders_form_with_error |
| Edit unknown pk gives 404 | Yes | test_edit_unknown_pk_returns_404 |
| payment_status not editable | Yes | test_edit_does_not_change_payment_status |
| AC-4 no-permission user denied on index and inspect | Yes | test_ac4_user_without_order_permission_denied_on_index / _on_inspect |
| AC-4 no-permission user cannot edit | Yes | test_ac4_user_without_order_permission_cannot_edit |
| AC-4 anonymous redirected to login | Yes | test_ac4_anonymous_redirected_to_login |
| User with cart.view_order gets 200 | Yes | test_ac4_user_with_view_permission_gets_200 |
| View-only user cannot change status | Yes | test_view_only_user_cannot_change_status |
| AC-5 inspect shows billing, delivery, items, total, reference | Yes | test_ac5_inspect_shows_all_order_details |
| Inspect unknown pk gives 404 | Yes | test_inspect_unknown_pk_returns_404 |
| Model: order_number format and uniqueness | Yes | test_order_number_format_after_create, test_order_numbers_are_unique |
| Model: default status and create timestamp, update_fields, __str__ | Yes | test_default_status_is_new_and_timestamped_on_create, test_save_with_update_fields_status_stamps_timestamp, test_str_uses_order_number |
| Checkout creates a paid order | Yes | CheckoutStatusTest.test_checkout_creates_paid_order_with_number_and_timestamp |
| Regression: OrderAdminTest and checkout tests | Yes | Existing tests, PASS in the Regression report |
| Migration 0002 backfill | No | Not tested. The design's testing strategy does not require it, so this is a gap only. |
| Add and delete views disabled | No | Not asserted. The design makes this conditional on Wagtail support. |
| Runtime probe orders-admin-anonymous-denied | FAILED | See Implementation bugs |

Code reviewer risk areas:
- OrderAdminTest: covered in the Regression report.
- Checkout order creation: covered by CheckoutStatusTest.
- Migration backfill: NOT covered (informational).
- Search, status filter and date filter: covered.
- Status edit stamping: covered. The add and delete part is not covered (informational).
- Access denial: covered.

F = 0. E is well above 80%: every testable error case is covered (permission denied, anonymous, invalid status, unknown pk, no match).

## Test quality assessment
The tests are well isolated. They use `TestCase` with per-test creation through a `make_order` helper. Timestamp tests set a known past value through `queryset.update` and then assert strictly later, so they are not flaky. Assertions check body content such as order numbers, labels, amounts, billing, delivery, items and the reference. Negative assertions (`assertNotIn`) confirm that search and filters exclude other orders. They also verify that a denied user sees no order data and that the DB state is unchanged. No test depends on ordering. Mocks are not used, which is appropriate. The Tester removed vacuous add and delete tests rather than keeping false-positive ones.

## Gaps identified
- Runtime probe `orders-admin-anonymous-denied` is mis-configured. The service log shows `GET /admin/orders/` returned 302 to `/admin/login/?next=/admin/orders/`, and the probe then followed the redirect and saw the login page (200). The route is covered by the passing test `test_ac4_anonymous_redirected_to_login`, so this is not counted in F. It still has to be re-run with redirects disabled, or with the login page accepted, before the runtime verdict can be PASSED.
- Migration 0002 backfill is untested (informational).
- Pagination is untested (informational).
- `add_view_enabled` and `delete_view_enabled` have no effect in Wagtail 8.1.1. Add and delete pages are reachable by a superuser. Minor and not an acceptance criterion. Either override the URLs or drop the claim.
- The design names the date range params `created_at_after` and `created_at_before`. The real names are `created_at_from` and `created_at_to`, and the tests use them. Minor doc mismatch in the design.
- test-results.md says there was no runtime check, but sdlc/runtime-check.md exists with a FAILED verdict. The report is inconsistent.
- sdlc/test-baseline.txt contains raw test log output, not a list of test names. It is not empty, and it shows the same single expected failure.
- I read only the first part of the test file (it was truncated after OrderEditTest). The remaining tests are judged from the Tester's report, which I trust as instructed.

## Implementation bugs
- [CRITICAL as recorded, under the rule that a FAILED runtime check is listed here] Runtime check verdict is FAILED. Probe `orders-admin-anonymous-denied` got HTTP 200, expected 302. My assessment is that the app behaves correctly (the server log shows 302 then the login page), so the cause is probe configuration and not an app defect. Code review sdlc/code-review.md is REJECTED because this finding is unresolved, and I do not override it. This stays blocking until the runtime check is re-run and PASSED. No application code change is expected.

## Recommendation
The test suite is adequate. It covers AC-1 to AC-5, the model behaviour and the checkout status. There are no regressions and the suite is green. The PR should not be merged yet, because the runtime check is FAILED and the code review's blocking finding is unresolved. Fix the probe so it does not follow redirects (or accepts the login page), re-run the runtime check, and confirm it is PASSED. After that, the tests need no further additions for approval. Optionally add a migration backfill test.
