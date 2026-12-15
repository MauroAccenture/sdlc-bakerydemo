# Test results

## Summary
Passed: 72 | Failed: 0 | Skipped: 0 | Duration: 6.260s

Command: `env DJANGO_SETTINGS_MODULE=bakerydemo.settings.test uv run python manage.py test -v 2` (from `app/`). Output: "Ran 72 tests in 6.260s", "OK". `ruff check .` and `ruff format --check .` were clean before the final run.

## Test cases
All tests in `bakerydemo/breads/tests/test_price.py` (41 tests, all New, all passed):

| Test | Status | New/Updated/Existing | Description |
|---|---|---|---|
| PriceModelTest.test_ac1_field_is_decimal_with_two_places_not_float | PASS | New | DecimalField, 2 places, not a float |
| PriceModelTest.test_ac1_field_is_optional | PASS | New | null and blank are allowed |
| PriceModelTest.test_ac1_decimal_price_is_stored | PASS | New | 4.50 is stored |
| PriceModelTest.test_ac1_unset_price_is_none | PASS | New | an unset price is NULL |
| PriceModelTest.test_ac4_negative_price_fails_full_clean | PASS | New | -1 raises ValidationError on price |
| PriceModelTest.test_ac4_zero_price_is_valid | PASS | New | 0.00 is accepted |
| PriceModelTest.test_ac4_smallest_negative_price_is_rejected | PASS | New | -0.01 is rejected |
| PriceEditorTest.test_ac1_field_panel_in_content_panels | PASS | New | FieldPanel for price |
| PriceEditorTest.test_ac1_form_class_contains_optional_price_field | PASS | New | the form has an optional price field |
| PriceEditorTest.test_ac1_create_with_price_stores_value | PASS | New | admin create stores 4.50 |
| PriceEditorTest.test_ac1_create_without_price_stores_null | PASS | New | empty price is stored as NULL |
| PriceEditorTest.test_ac1_edit_and_publish_updates_price | PASS | New | admin edit updates the price |
| PriceEditorTest.test_ac1_boundary_zero_and_max_are_accepted | PASS | New | 0.00 and 9999.99 are accepted |
| PriceEditorTest.test_ac4_negative_price_is_rejected_and_nothing_stored | PASS | New | admin form error, nothing saved |
| PriceEditorTest.test_ac4_negative_price_on_edit_keeps_existing_price | PASS | New | a rejected edit keeps the old price |
| PriceEditorTest.test_non_numeric_price_is_rejected | PASS | New | "Enter a number." |
| PriceEditorTest.test_too_many_decimals_is_rejected | PASS | New | 3 decimals are rejected |
| PriceEditorTest.test_too_many_integer_digits_is_rejected | PASS | New | 5 integer digits are rejected |
| PriceDetailPageTest.test_ac1_detail_page_shows_label_and_price_in_meta_block | PASS | New | "Price" and €4.50 inside the meta block |
| PriceDetailPageTest.test_ac1_detail_page_hides_price_when_null | PASS | New | no price element when NULL |
| PriceDetailPageTest.test_ac1_zero_price_is_shown | PASS | New | €0.00 is shown |
| PriceDetailPageTest.test_origin_type_ingredients_still_render_with_price | PASS | New | Origin, Type and Ingredients still render |
| PriceListingTest.test_ac5_breads_index_card_shows_price | PASS | New | the card contains the price element |
| PriceListingTest.test_ac5_card_without_price_shows_no_price_element | PASS | New | a NULL price shows no element |
| PriceListingTest.test_ac5_each_priced_card_shows_its_own_price | PASS | New | each card shows its own price |
| PriceListingTest.test_ac5_card_hides_price_without_show_price_flag | PASS | New | no price without show_price |
| PriceListingTest.test_ac5_card_shows_price_with_show_price_flag | PASS | New | price with show_price |
| PriceListingTest.test_ac5_card_with_flag_but_null_price_shows_nothing | PASS | New | flag set and NULL price |
| PriceListingTest.test_ac5_other_index_page_using_listing_card_shows_no_price | PASS | New | the home page shows no price |
| PriceApiTest.test_ac1_api_detail_includes_price_string | PASS | New | API returns "4.50" |
| PriceApiTest.test_ac1_api_detail_includes_null_price | PASS | New | API returns null |
| PriceMigrationTest.test_ac2_null_prices_get_random_price_in_range_with_two_decimals | PASS | New | 2.00 to 15.00, 2 decimals |
| PriceMigrationTest.test_ac2_pre_existing_null_pages_are_all_filled | PASS | New | no NULL prices left |
| PriceMigrationTest.test_ac2_runs_without_error_when_no_pages_exist | PASS | New | an empty table is fine |
| PriceMigrationTest.test_ac3_admin_set_price_is_not_overwritten_by_reruns | PASS | New | 9.99 survives two runs |
| PriceMigrationTest.test_ac3_rerun_leaves_already_generated_prices_unchanged | PASS | New | idempotent |
| PriceMigrationTest.test_ac3_reverse_is_noop_and_keeps_price | PASS | New | reverse is noop, price kept |
| PriceMigrationTest.test_makemigrations_check_reports_no_changes | PASS | New | no model drift |
| PriceMigrationTest.test_schema_migration_0013_adds_nullable_price_after_0012 | PASS | New | 0013 is correct |
| PriceMigrationTest.test_data_migration_0014_follows_0013_and_is_latest_leaf | PASS | New | 0014 is the leaf |
| PriceFixtureTest.test_ac2_demo_fixture_bread_pages_all_carry_valid_price | PASS | New | every fixture bread has a valid price |
| GlutenFreeMigrationTest.test_ac6_migration_0012_is_latest_breads_leaf | PASS | Updated | design-mandated: now asserts 0012 is an ancestor of the single leaf |

The other 30 existing tests (base, blog, breads gluten-free) also ran and passed. They are untouched.

## Regression report
| Existing test | Result | Classification | Notes |
|---|---|---|---|
| test_gluten_free.GlutenFreeMigrationTest.test_ac6_migration_0012_is_latest_breads_leaf | PASS | UPDATED | It asserted that 0012 is the leaf. Migrations 0013 and 0014 are now the leaves, so it asserts 0012 is an ancestor of the single leaf. |
| All other existing tests (30) | PASS | PASSING | untouched and green |

## Coverage areas
Covered:
- Model field definition and validation (AC-1, AC-4).
- Admin create and edit, including negative, non-numeric and boundary input (AC-1, AC-4).
- Detail page rendering, including NULL and 0.00 prices, and the Origin, Type and Ingredients blocks (AC-1).
- Pages API output (AC-1).
- Listing cards, the `show_price` guard, and a shared-card regression on the home page (AC-5).
- Data migration: range, decimals, idempotency, reverse no-op and an empty table (AC-2, AC-3).
- Schema migration graph and no model drift.
- The demo fixture JSON carries a valid price for every bread page.

Not covered:
- The runtime check was not executed by me, so AC-2 to AC-5 are verified only by this test suite.
- `load_initial_data` is not run end to end. Only the fixture JSON content is asserted.
- The migration is exercised by calling `set_prices` directly, not through the migration executor.

## Implementation bugs found
None

## Non-blocking observations
- [note] `load_initial_data` is not exercised. The fixture test asserts the JSON content only, so the AC-6 "demo data loads without error" clause is covered indirectly.
- [note] No design-listed `/breads/` probe against a live server was run by the tester. Listing rendering is covered by test-client requests to a test-created index.
