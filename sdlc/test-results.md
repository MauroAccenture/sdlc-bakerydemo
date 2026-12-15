# Test results

## Summary
Passed: 191 | Failed: 2 | Skipped: 0 | Duration: 20.752s
(Full suite: `env DJANGO_SETTINGS_MODULE=bakerydemo.settings.test .venv/bin/python manage.py test`, "Ran 193 tests", "FAILED (failures=2, expected failures=1)". Passed is 193 minus 2 failures; the one expected failure is counted inside the 191.)

Lint and checks: `ruff check` passed, `ruff format --check` passed, `manage.py check` found no issues. `makemigrations --check` FAILED: it wants to create `cart/migrations/0003_initial.py` ("+ Create model Order").

I ran the tests with `.venv/bin/python`, not `uv run`. I did not reproduce the official `uv run` command.

## Test cases
Only tests whose result line I saw in the runner output are listed. The output was truncated, so the list is partial. The full-suite run shows no other failures.

| Test | Status | New/Updated/Existing | Description |
|---|---|---|---|
| orders OrderCreationTest.test_ac1_valid_post_creates_completed_paid_order_with_item | PASS | New | AC-1 Order and item created with snapshot values |
| orders OrderCreationTest.test_ac1_multi_quantity_line_and_total_is_sum_of_lines | PASS | New | AC-1 3 x 4.50 = 13.50, total equals the sum of the lines |
| orders OrderCreationTest.test_ac1_same_as_billing_copies_billing_into_delivery | PASS | New | AC-1 billing copied to delivery |
| orders OrderCreationTest.test_ac1_distinct_delivery_address_is_kept | PASS | New | AC-1 separate delivery address kept |
| orders OrderCreationTest.test_ac1_two_orders_get_distinct_order_numbers | PASS | New | AC-1 order numbers are unique and start with BK- |
| orders OrderConfirmationTest.test_ac2_redirects_to_confirmation_url | PASS | New | AC-2 redirect target |
| orders OrderConfirmationTest.test_ac2_confirmation_shows_message_number_and_home_link | PASS | New | AC-2 message, order number, home link |
| orders OrderConfirmationTest.test_ac2_other_session_is_redirected_home | PASS | New | AC-2 session gate |
| orders OrderConfirmationTest.test_ac2_unknown_order_number_redirects_home | PASS | New | AC-2 unknown number redirects to / |
| orders OrderConfirmationTest.test_ac2_confirmation_without_any_order_redirects_home | PASS | New | AC-2 no order in session |
| orders OrderConfirmationTest.test_ac2_confirmation_lists_item_prices | PASS | New | AC-2 item prices shown |
| orders OrderConfirmationTest.test_confirmation_post_returns_405 | PASS | New | POST on the confirmation page returns 405 |
| orders NoOrderOnFailureTest.test_ac4_invalid_form_creates_nothing_and_keeps_cart | PASS | New | AC-4 invalid form |
| orders NoOrderOnFailureTest.test_ac4_payment_failure_creates_nothing_and_keeps_cart | PASS | New | AC-4 failing provider |
| orders NoOrderOnFailureTest.test_ac4_database_error_rolls_back_and_keeps_cart | PASS | New | AC-4 DatabaseError on bulk_create rolls back, error text shown |
| orders PriceSnapshotTest.test_ac5_item_keeps_price_after_bread_price_change | PASS | New | AC-5 price snapshot |
| orders PriceSnapshotTest.test_ac5_item_keeps_name_after_bread_title_change | PASS | New | AC-5 name snapshot |
| orders PriceSnapshotTest.test_ac5_admin_inspect_still_renders_after_price_change | PASS | New | AC-5 admin inspect page |
| cart test_checkout_payment.* (MockPayPalCheckoutTest, NoOrderTest, SecondProviderCheckoutTest, OrderAdminTest) | PASS | Updated | Repointed to orders.Order and the confirmation redirect. Only the aggregate result is visible: the full suite has no failure in this module. |
| breads GlutenFreeMigrationTest.test_ac7_makemigrations_check_reports_no_changes | FAIL | Existing | See Regression report |
| breads PriceMigrationTest.test_makemigrations_check_reports_no_changes | FAIL | Existing | See Regression report |

## Regression report
| Existing test | Result | Classification | Notes |
|---|---|---|---|
| breads.tests.test_gluten_free.GlutenFreeMigrationTest.test_ac7_makemigrations_check_reports_no_changes | FAIL | REGRESSION | The baseline run was OK (171 tests, no failures). It now fails because `cart/models.py` still defines the old `Order` model. |
| breads.tests.test_price.PriceMigrationTest.test_makemigrations_check_reports_no_changes | FAIL | REGRESSION | Same cause. |
| All other existing tests (cart, breads, base, payments, etc.) | PASS | PASSING | No other failures in the full suite. |

## Coverage areas
Covered:
- AC-1: order and item snapshots, multi-quantity line, total equals the sum of the lines, same-as-billing, separate delivery address, unique order numbers.
- AC-2: redirect, message, order number, home link, session gate, unknown number, 405 on POST.
- AC-3: the cart session is empty and the header count is 0 after an order.
- AC-4: invalid form, payment failure, DB error rollback, retry after a failure.
- AC-5: price and name snapshot, admin inspect page.

Not covered:
- A real database migration run and a runtime check against a live server.
- `load_initial_data` was not tested.
- A tampered `NaN` or `Infinity` `unit_price` in the session was not tested.
- Order-number collision retry in `Order.save()` was not tested.

## Implementation bugs found
- [major] `bakerydemo/cart/models.py` still contains the old `Order` model. The build summary says it was reduced to a docstring. Observed: `makemigrations --check` reports "cart/migrations/0003_initial.py + Create model Order", and two existing migration-check tests in breads fail. Expected: `cart/models.py` is docstring-only so it matches migration `cart/0002_delete_order` and "No changes detected". The pipeline's own build gate would also fail. The build summary's claim that it passed does not match the files on disk.

## Non-blocking observations
- [note] The build summary says the targeted tests were not run in the Coder's last pass.
- [note] The runtime probe `confirmation-unknown-order-redirects-home` follows redirects. The Coder noted that the view returns 302 correctly.

A = 2
B = 1
The new orders tests and the updated cart payment tests pass. The old `Order` model left in `cart/models.py` fails the migration check and two existing breads tests.
REJECTED
