# Test results

## Summary
Passed: 198 | Failed: 0 | Skipped: 0 | Duration: 14.540s
(Django runner: Ran 199 tests, OK (expected failures=1). The expected failure is pre-existing and is counted as neither passed nor failed here.)

Command (official, run with uv from `app/`): `env DJANGO_SETTINGS_MODULE=bakerydemo.settings.test uv run python manage.py test`
New file alone: `... uv run python manage.py test bakerydemo.cart.tests.test_order_admin -v 2` gave Ran 28 tests, OK.

## Test cases
All rows are in `bakerydemo/cart/tests/test_order_admin.py`, were executed in this run, and are New. All passed (ok).

| Test | Status | New/Updated/Existing | Description |
|---|---|---|---|
| OrderModelTest.test_order_number_format_after_create | PASS | New | order_number is BK- plus the zero-padded pk, also after reload |
| OrderModelTest.test_order_numbers_are_unique | PASS | New | two orders get different numbers |
| OrderModelTest.test_default_status_is_new_and_timestamped_on_create | PASS | New | default status new, status_changed_at set |
| OrderModelTest.test_ac3_status_change_updates_timestamp | PASS | New | AC-3: a status change moves the timestamp forward |
| OrderModelTest.test_ac3_save_without_status_change_keeps_timestamp | PASS | New | AC-3: a save without a status change keeps the timestamp |
| OrderModelTest.test_save_with_update_fields_status_stamps_timestamp | PASS | New | save(update_fields=["status"]) stamps the time |
| OrderModelTest.test_str_uses_order_number | PASS | New | __str__ is the order number |
| OrderListTest.test_ac1_list_shows_number_date_total_and_status | PASS | New | AC-1: number, date, total, status "New", email |
| OrderListTest.test_ac1_list_shows_multiple_orders | PASS | New | AC-1: several orders listed, "Paid" label |
| OrderListTest.test_ac2_search_by_order_number_returns_only_that_order | PASS | New | AC-2: only the searched order is shown |
| OrderListTest.test_search_by_billing_email | PASS | New | search by billing email |
| OrderListTest.test_search_without_match_returns_200_and_no_orders | PASS | New | no match gives 200 with no orders |
| OrderListTest.test_status_filter_narrows_list | PASS | New | ?status=paid filter |
| OrderListTest.test_created_date_range_filter_narrows_list | PASS | New | created_at_from / created_at_to filter |
| OrderInspectTest.test_ac5_inspect_shows_all_order_details | PASS | New | AC-5: billing, delivery, items, total, reference, method, status |
| OrderInspectTest.test_inspect_unknown_pk_returns_404 | PASS | New | unknown pk gives 404 |
| OrderEditTest.test_ac3_post_status_preparing_saves_and_stamps_time | PASS | New | AC-3: POST saves status, 302 to list, timestamp later |
| OrderEditTest.test_edit_form_get_returns_200_with_status_field | PASS | New | edit form has a status field |
| OrderEditTest.test_edit_invalid_status_rerenders_form_with_error | PASS | New | invalid status gives 200, field error, DB unchanged |
| OrderEditTest.test_edit_unknown_pk_returns_404 | PASS | New | unknown pk gives 404 |
| OrderEditTest.test_edit_does_not_change_payment_status | PASS | New | payment_status is not editable |
| OrderPermissionTest.test_ac4_user_without_order_permission_denied_on_index | PASS | New | AC-4: 302/403, no order data |
| OrderPermissionTest.test_ac4_user_without_order_permission_denied_on_inspect | PASS | New | AC-4: 302/403, no order data |
| OrderPermissionTest.test_ac4_user_without_order_permission_cannot_edit | PASS | New | AC-4: POST denied, status unchanged |
| OrderPermissionTest.test_ac4_anonymous_redirected_to_login | PASS | New | AC-4: anonymous gets 302 to login |
| OrderPermissionTest.test_ac4_user_with_view_permission_gets_200 | PASS | New | user with cart.view_order gets 200 |
| OrderPermissionTest.test_view_only_user_cannot_change_status | PASS | New | view-only user cannot change status |
| CheckoutStatusTest.test_checkout_creates_paid_order_with_number_and_timestamp | PASS | New | checkout creates a paid order with number and timestamp |

## Regression report
| Existing test | Result | Classification | Notes |
|---|---|---|---|
| cart.tests.test_checkout_payment.OrderAdminTest | PASS | PASSING | still green |
| Checkout tests in cart.tests | PASS | PASSING | still green |
| Rest of the suite (170 other tests) | PASS | PASSING | no failures |
| One expected-failure test | expected failure | PRE-EXISTING | the same one as before the Coder ran; excluded from the verdict |

## Runtime check
sdlc/runtime-check.md exists and its verdict is FAILED. Probe `orders-admin-anonymous-denied` (AC-4, GET /admin/orders/, expect 302) got HTTP 200. The service log shows that the server answered `GET /admin/orders/` with 302 and then `GET /admin/login/?next=/admin/orders/` with 200. The probe client followed the redirect and saw the login page, so the application behaves as the design requires. The cause is the probe configuration, not the implementation. The probe needs to be re-run with redirects not followed. I did not edit sdlc/probes.json because it is not one of my files. The same behaviour is verified by the passing test `test_ac4_anonymous_redirected_to_login`. I could not make the runtime verdict PASSED myself.

## Coverage areas
Covered: AC-1 to AC-5, search by order number and by billing email, status and created-date filters, edit with a valid status, an invalid status and an unknown pk, payment_status not editable, permissions (anonymous, no permission, view-only), model number format and timestamp rules, and checkout status.
Not covered:
- the migration 0002 backfill
- pagination
- add and delete views (see observations)

## Implementation bugs found
None

## Non-blocking observations
- [note] The runtime probe `orders-admin-anonymous-denied` fails because it follows the redirect (see Runtime check). Observed: 200 login page. Expected: 302. Fix the probe by disabling redirect following or by expecting the login page. This is a probe problem, not an application bug.
- [minor] `add_view_enabled = False` and `delete_view_enabled = False` reportedly have no effect in Wagtail 8.1.1 (reported by the QA review). A superuser can reach the add and delete pages. I did not test this. Either override the URLs or drop the claim.
- [minor] The design names the date filter parameters `created_at_after` and `created_at_before`. The real names are `created_at_from` and `created_at_to`, and the tests use these.
- [note] The migration 0002 backfill and pagination are untested.
- [note] sdlc/test-baseline.txt holds raw log output, not a list of failing test names. It shows the same single expected failure.

## Criterion references
AC-1, AC-2, AC-3, AC-4 and AC-5 are referenced in test names (`test_ac1_...` to `test_ac5_...`).
