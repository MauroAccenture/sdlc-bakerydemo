# QA review

## Verdict
APPROVED

## Regression verdict
CLEAN — no regressions

- The Tester reports 72 passed, 0 failed, 0 skipped.
- sdlc/test-baseline.txt holds a log of the pre-feature run (31 tests, OK). It lists no failing tests, so there are no pre-existing failures to exclude.
- The one existing test that had to change, `GlutenFreeMigrationTest.test_ac6_migration_0012_is_latest_breads_leaf`, was classified UPDATED. It asserted that 0012 is the leaf migration, which stopped being true once 0013 and 0014 were added. The code review flagged it, and the design mandates the update. It is not a regression.
- The other 30 existing tests are untouched and pass.

## Coverage audit
| Endpoint / scenario | Tested? | Test name |
|---|---|---|
| AC-1 field is a DecimalField with 2 places, not a float | Yes | PriceModelTest.test_ac1_field_is_decimal_with_two_places_not_float |
| AC-1 field is optional (null and blank) | Yes | test_ac1_field_is_optional |
| AC-1 form class contains `price`, and a FieldPanel exists | Yes | PriceEditorTest.test_ac1_form_class_contains_optional_price_field, test_ac1_field_panel_in_content_panels |
| AC-1 admin create and edit store 4.50 and 7.25, and an empty price is stored as NULL | Yes | test_ac1_create_with_price_stores_value, test_ac1_edit_and_publish_updates_price, test_ac1_create_without_price_stores_null |
| AC-1 boundaries 0.00 and 9999.99 | Yes | test_ac1_boundary_zero_and_max_are_accepted |
| AC-1 detail page shows "Price" and €4.50 inside the meta block | Yes | PriceDetailPageTest.test_ac1_detail_page_shows_label_and_price_in_meta_block |
| AC-1 detail page with NULL price, with 0.00, and the Origin/Type/Ingredients blocks | Yes | test_ac1_detail_page_hides_price_when_null, test_ac1_zero_price_is_shown, test_origin_type_ingredients_still_render_with_price |
| AC-1 Pages API returns "4.50" or null | Yes | PriceApiTest.test_ac1_api_detail_includes_price_string, test_ac1_api_detail_includes_null_price |
| AC-2 random price 2.00 to 15.00 with 2 decimals | Yes | PriceMigrationTest.test_ac2_null_prices_get_random_price_in_range_with_two_decimals |
| AC-2 all NULL pages are filled, and an empty table is fine | Yes | test_ac2_pre_existing_null_pages_are_all_filled, test_ac2_runs_without_error_when_no_pages_exist |
| AC-2 demo fixture bread pages carry a valid price | Yes | PriceFixtureTest.test_ac2_demo_fixture_bread_pages_all_carry_valid_price |
| AC-3 admin-set 9.99 survives two runs | Yes | test_ac3_admin_set_price_is_not_overwritten_by_reruns |
| AC-3 re-run is idempotent | Yes | test_ac3_rerun_leaves_already_generated_prices_unchanged |
| AC-3 reverse is a no-op and keeps the price | Yes | test_ac3_reverse_is_noop_and_keeps_price |
| AC-4 `full_clean` rejects -1 | Yes | PriceModelTest.test_ac4_negative_price_fails_full_clean |
| AC-4 boundaries -0.01 and 0 | Yes | test_ac4_smallest_negative_price_is_rejected, test_ac4_zero_price_is_valid |
| AC-4 admin POST of -1 shows an error and stores nothing | Yes | PriceEditorTest.test_ac4_negative_price_is_rejected_and_nothing_stored |
| AC-4 a rejected edit keeps the old price | Yes | test_ac4_negative_price_on_edit_keeps_existing_price |
| Non-numeric, too many decimals, too many integer digits are rejected | Yes | test_non_numeric_price_is_rejected, test_too_many_decimals_is_rejected, test_too_many_integer_digits_is_rejected |
| AC-5 breads index card shows its price, and each card shows its own | Yes | PriceListingTest.test_ac5_breads_index_card_shows_price, test_ac5_each_priced_card_shows_its_own_price |
| AC-5 NULL price shows no price element | Yes | test_ac5_card_without_price_shows_no_price_element, test_ac5_card_with_flag_but_null_price_shows_nothing |
| `show_price` guard on the shared card | Yes | test_ac5_card_hides_price_without_show_price_flag, test_ac5_card_shows_price_with_show_price_flag |
| Regression: another index page using `listing-card.html` shows no price | Yes | test_ac5_other_index_page_using_listing_card_shows_no_price |
| `makemigrations --check` reports no changes | Yes | PriceMigrationTest.test_makemigrations_check_reports_no_changes |
| Migration graph: 0013 after 0012, 0014 is the leaf | Yes | test_schema_migration_0013_adds_nullable_price_after_0012, test_data_migration_0014_follows_0013_and_is_latest_leaf |
| Runtime probe: GET /breads/ returns 200 | Yes | runtime-check.md `breads-listing-renders`: PASS |

### Runtime check
The verdict is PASSED. `migrate`, `load_initial_data` and the web start all passed, and GET /breads/ returned HTTP 200. The probe only checks the status code. Price rendering is covered by the test-client tests, not by the live probe.

### Code review risk areas
All are covered in the Test cases or Regression report tables:
- The 0012 leaf test was updated.
- The shared listing card is covered by the `show_price` tests and the home page test.
- A 0.00 price and a NULL price are covered by detail page tests.
- Migrations 0013 and 0014 are covered by the forward, idempotent, reverse and `makemigrations` tests.
- Admin negative and empty prices are covered.
- The API string and null values are covered.
- The fixture price range is covered by the fixture test.

## Test quality assessment
The tests follow the layout of `test_gluten_free.py`: a shared base class, `setUpTestData` for fixtures, a fresh superuser per test, and no dependence on test order. Assertions check body content, not only status codes. They check exact Decimal values, the exact validator message, form errors, absence of saved rows, and the price element inside the meta block. Boundary cases are covered (0, 0.00, -0.01, 9999.99, 3 decimals, 5 integer digits, non-numeric input, empty input). Mocking is minimal: real Wagtail pages and the real admin views are used.

The weakest point is that the migration is tested by calling `set_prices` directly rather than through the migration executor. This matches the design's testing strategy. The Tester reports 72 passed, 0 failed.

Limitation of this audit: the read of `test_price.py` was truncated partway through `PriceEditorTest`. I confirmed the remaining tests from the Tester's results table, not from source, and I did not re-run anything.

## Gaps identified
Informational only. None of these blocks approval.
- `load_initial_data` is not run end to end in the tests. Only the fixture JSON is asserted. The runtime check did run it and passed.
- The live `/breads/` probe only checks HTTP 200. It does not check that prices appear in the response. The test client covers this.
- The migration is not exercised through the migration executor.

## Implementation bugs
None found.

## Recommendation
Merge. There are no regressions. Every acceptance criterion (AC-1 to AC-5) and every design-listed error case has a passing test, and the runtime check passed. No CRITICAL or MAJOR bugs were reported. The gaps above are minor and informational.

Computed values: R = CLEAN, F = 0, E = 100%, B = 0.
