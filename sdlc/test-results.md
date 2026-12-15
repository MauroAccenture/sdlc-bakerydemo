# Test results

## Summary
Passed: 190 (includes 1 expected failure) | Failed: 2 | Skipped: 0 | Duration: 20.141s
(Full suite: `env DJANGO_SETTINGS_MODULE=bakerydemo.settings.test uv run python manage.py test`, run from `app/`: "Ran 193 tests ... FAILED (failures=2, expected failures=1)". Baseline was 171 tests, OK.)
Targeted run `manage.py test bakerydemo.orders bakerydemo.cart`: Ran 106 tests, OK (expected failures=1).

## Test cases
| Test | Status | New/Updated/Existing | Description |
|---|---|---|---|
| orders.OrderCreationTest.test_ac1_valid_post_creates_completed_paid_order_with_item | PASS | New | AC-1 order and item snapshot saved |
| orders.OrderCreationTest.test_ac1_multi_quantity_line_and_total_is_sum_of_lines | PASS | New | AC-1 3 x 4.50 = 13.50, total is sum |
| orders.OrderCreationTest.test_ac1_same_as_billing_copies_billing_into_delivery | PASS | New | AC-1 |
| orders.OrderCreationTest.test_ac1_distinct_delivery_address_is_kept | PASS | New | AC-1 |
| orders.OrderCreationTest.test_ac1_two_orders_get_distinct_order_numbers | PASS | New | AC-1 |
| orders.OrderConfirmationTest.test_ac2_redirects_to_confirmation_url | PASS | New | AC-2 |
| orders.OrderConfirmationTest.test_ac2_confirmation_shows_message_number_and_home_link | PASS | New | AC-2 message, number, home link |
| orders.OrderConfirmationTest.test_ac2_confirmation_lists_item_prices | PASS | New | AC-2 |
| orders.OrderConfirmationTest.test_ac2_other_session_is_redirected_home | PASS | New | AC-2 session gate |
| orders.OrderConfirmationTest.test_ac2_unknown_order_number_redirects_home | PASS | New | AC-2 |
| orders.OrderConfirmationTest.test_ac2_confirmation_without_any_order_redirects_home | PASS | New | AC-2 |
| orders.OrderConfirmationTest.test_confirmation_post_returns_405 | PASS | New | non-GET returns 405 (counted in the OK of the 106-test run; log line interleaved with output) |
| orders.CartClearedTest.test_ac3_cart_session_is_empty_after_order | PASS | New | AC-3 |
| orders.CartClearedTest.test_ac3_header_count_is_zero_after_order | PASS | New | AC-3 |
| orders.CartClearedTest.test_ac3_header_count_before_order_was_nonzero | PASS | New | AC-3 control |
| orders.NoOrderOnFailureTest.test_ac4_invalid_form_creates_nothing_and_keeps_cart | PASS | New | AC-4 |
| orders.NoOrderOnFailureTest.test_ac4_payment_failure_creates_nothing_and_keeps_cart | PASS | New | AC-4 |
| orders.NoOrderOnFailureTest.test_ac4_database_error_rolls_back_and_keeps_cart | PASS | New | AC-4 DatabaseError rollback (in OK of 106-test run) |
| orders.NoOrderOnFailureTest.test_ac4_failed_attempt_then_retry_succeeds | PASS | New | AC-4 (in OK of 106-test run) |
| orders.PriceSnapshotTest.test_ac5_item_keeps_price_after_bread_price_change | PASS | New | AC-5 |
| orders.PriceSnapshotTest.test_ac5_item_keeps_name_after_bread_title_change | PASS | New | AC-5 |
| orders.PriceSnapshotTest.test_ac5_admin_inspect_still_renders_after_price_change | PASS | New | AC-5 |
| cart.test_checkout_payment (valid post / redirect / fake provider tests) | PASS | Updated | new Order import, confirmation redirect |
| cart.test_checkout.CheckoutSubmitTest (3 redirect tests, follow, clears cart) | PASS | Updated | design-mandated redirect and cart clearing |
| breads.test_gluten_free.GlutenFreeMigrationTest.test_ac7_makemigrations_check_reports_no_changes | FAIL | Existing | "Migrations for 'cart': 0003_initial + Create model Order" |
| breads.test_price.PriceMigrationTest.test_makemigrations_check_reports_no_changes | FAIL | Existing | same cause |

## Regression report
| Existing test | Result | Classification | Notes |
|---|---|---|---|
| breads.test_gluten_free...test_ac7_makemigrations_check_reports_no_changes | FAIL | REGRESSION | passed in baseline; `cart/models.py` still defines `Order` |
| breads.test_price...test_makemigrations_check_reports_no_changes | FAIL | REGRESSION | same cause |
| cart.test_checkout / test_checkout_payment (updated tests) | PASS | UPDATED | design-mandated behaviour change |
| all other existing tests | PASS | PASSING | 190 pass |

## Coverage areas
Covered: AC-1 to AC-5, session gate, unknown number, 405, DB-error rollback, retry after failure, admin inspect after price change.
Not covered: a live-server runtime check (not performed by me); the official `uv run` command was used; `load_initial_data` not tested; a tampered NaN/Infinity unit_price is not tested at checkout; order-number collision retry not tested.

## Implementation bugs found
- [major] `bakerydemo/cart/models.py` still defines `class Order` although the design and build summary say it was removed. `makemigrations --check` reports "cart/0003_initial: Create model Order" (it would recreate the table that `0002_delete_order` drops), and two existing tests fail. Expected: cart/models.py without Order and no pending model changes.

## Non-blocking observations
- [minor] The build summary claims `makemigrations --check` passes; it fails in the current tree.
- [note] Three tests that print log lines were not listed individually by the compact grep; they are counted in the OK result of the 106-test run.
