# Test results

## Summary
Passed: 214 | Failed: 0 | Skipped: 0 | Duration: 11.805s
(Full suite, official command `env DJANGO_SETTINGS_MODULE=bakerydemo.settings.test uv run python manage.py test` from `app/`. The runner reported "OK (expected failures=1)"; the expected failure is pre-existing and counted in the 214. The new file alone ran 15 tests in 1.383s, all OK.)

Build and lint gates (all run via `uv run`): `ruff check .` passed, `ruff format --check .` passed (71 files already formatted), `manage.py check` reported no issues, `makemigrations --check --noinput` reported no changes.

## Test cases
All in `bakerydemo/cart/tests/test_order_placement.py`, all NEW, all executed and passing (15 tests).
| Test | Status | New/Updated/Existing | Description |
|---|---|---|---|
| OrderCreationTest.test_ac1_valid_post_creates_order_and_items_with_snapshots | PASS | New | AC-1: 1 Order, 2 OrderItems; unit_price, quantity, line_total match the cart; Order.total (12.00) equals the sum of items |
| OrderCreationTest.test_ac1_single_item_order_creates_one_order_item | PASS | New | AC-1: single-item order creates one item and total 4.50 |
| OrderCreationTest.test_ac1_order_item_str_shows_quantity_and_name | PASS | New | AC-1: OrderItem __str__ is "1 x Priced loaf" |
| ConfirmationPageTest.test_ac2_confirmation_shows_message_order_number_and_home_link | PASS | New | AC-2: follows the redirect; page has the heading, the message, the order number and href="/" |
| ConfirmationPageTest.test_ac2_confirmation_without_session_order_redirects_to_cart | PASS | New | AC-2: no session order redirects to /cart/ |
| ConfirmationPageTest.test_confirmation_with_unknown_order_number_redirects_to_cart | PASS | New | Unknown session order number redirects to /cart/ |
| ConfirmationPageTest.test_confirmation_post_returns_405 | PASS | New | POST on the confirmation URL returns 405 |
| CartClearingTest.test_ac3_cart_empty_and_header_count_zero_after_order | PASS | New | AC-3: session cart empty, cart page header count 0 |
| CartClearingTest.test_ac3_header_count_zero_on_other_page_after_order | PASS | New | AC-3: header count 0 on a non-cart page |
| CartClearingTest.test_ac3_checkout_after_order_redirects_to_cart | PASS | New | AC-3: checkout after the order redirects to the cart (empty) |
| FailureKeepsCartTest.test_ac4_invalid_form_creates_nothing_and_keeps_cart | PASS | New | AC-4a: invalid form gives 200, no Order or OrderItem, cart intact (count 3) |
| FailureKeepsCartTest.test_ac4_payment_failure_creates_nothing_and_keeps_cart | PASS | New | AC-4b: charge patched to fail; no Order or OrderItem, cart intact, no session order number, error shown |
| FailureKeepsCartTest.test_ac4_item_creation_error_rolls_back_order_and_keeps_cart | PASS | New | AC-4c: bulk_create patched to raise; Order rolled back, cart intact, no session order number |
| SnapshotTest.test_ac5_price_change_does_not_alter_order_items_or_lines | PASS | New | AC-5: after BreadPage.price changes, OrderItem unit_price/line_total, Order.lines and total are unchanged |
| SnapshotTest.test_ac5_deleting_order_cascades_to_items | PASS | New | Deleting an Order cascades to its items |

## Regression report
| Existing test | Result | Classification | Notes |
|---|---|---|---|
| Existing cart tests (test_cart.py, test_order_admin.py) | PASS | PASSING | Untouched and green |
| test_checkout.py | PASS | UPDATED | Design-mandated change by the Coder (3b): redirect target, confirmation test, cart cleared after success |
| test_checkout_payment.py | PASS | UPDATED | Design-mandated change by the Coder (3b): redirect target, confirmation shows order number |
| Remaining suite (214 total) | PASS | PASSING | No failures |
| 1 expected failure (unittest expectedFailure) | XFAIL | PRE-EXISTING | Already present in the baseline run (199 tests, OK expected failures=1) |

## Coverage areas
Covered: AC-1 to AC-5, the transaction rollback on item-creation error, the payment-failure path, the confirmation redirect when there is no session order or an unknown one, 405 on POST, and the cascade delete.
Runtime check: `sdlc/runtime-check.md` exists with verdict PASSED (migrate and `load_initial_data` setup steps passed; both probes passed). This is consistent with the unit results. The checkout POST probe received 403 from CSRF as an anonymous request, so it does not exercise order creation. That path is covered by the Django test client tests above.
Not covered: the migration's RunPython backfill from `Order.lines` is not tested on existing data. Concurrent checkouts are not tested.

## Implementation bugs found
None

## Non-blocking observations
- [note] The full-suite log shows a traceback `decimal.InvalidOperation` in `_build_lines` (views.py line 50), logged by an existing test, so pre-existing behaviour. A tampered session `unit_price` of NaN or Infinity passes `Cart._clean` (Decimal parses it) and can cause a 500 on the cart or checkout. This is not tested here and is not a defect of the new feature.
- [note] A backfill test for migration 0003 (Orders with legacy `lines` JSON) would be a useful extra test.
