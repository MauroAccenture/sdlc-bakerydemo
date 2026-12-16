# Test results

## Summary
Passed: 25 | Failed: 0 | Skipped: 0 | Duration: 1.987s

Full suite command (run from `app/`): `env DJANGO_SETTINGS_MODULE=bakerydemo.settings.test uv run python manage.py test`. 25 tests ran, which is the 11 baseline tests plus the 14 new ones. `uv run` was used as the official command says.
Targeted run of `bakerydemo.breads.test_gluten_free`: 14 tests, OK, 1.197s.

Build and lint gate: `uv run ruff check .` passed, `uv run ruff format --check .` passed (47 files), `uv run python manage.py makemigrations --check --noinput --dry-run` reported no changes detected, and `manage.py check` reported no issues.

Runtime check: `sdlc/runtime-check.md` has verdict PASSED. Migrate and `load_initial_data` passed, the web server started, and probe `api-bread-gluten-free-field` (GET /api/v2/pages/?type=breads.BreadPage&fields=gluten_free) returned HTTP 200. The `/api/v2/pages/` path is confirmed by `bakerydemo/urls.py` (`api/v2/`).

## Test cases
All in `bakerydemo/breads/test_gluten_free.py`. All are New and all passed.
| Test | Status | New/Updated/Existing | Description |
|---|---|---|---|
| GlutenFreeAdminTest.test_ac1_form_class_has_gluten_free_field | PASS | New | AC-1: edit handler form class has `gluten_free` in base_fields |
| GlutenFreeAdminTest.test_ac1_admin_edit_view_shows_checkbox | PASS | New | AC-1: admin edit view returns 200 and contains `name="gluten_free"` |
| GlutenFreeAdminTest.test_ac1_posting_checked_saves_true | PASS | New | AC-1: publishing with the box checked saves True |
| GlutenFreeAdminTest.test_ac1_posting_unchecked_saves_false | PASS | New | AC-1: publishing with the box unchecked saves False, from a True start |
| GlutenFreeDetailPageTest.test_ac2_detail_page_shows_gluten_free_when_true | PASS | New | AC-2: detail page contains "Gluten free" and "Dietary" |
| GlutenFreeDetailPageTest.test_ac3_detail_page_hides_gluten_free_when_false | PASS | New | AC-3: detail page has neither "Gluten free" nor "Dietary" |
| GlutenFreeDetailPageTest.test_ac3_detail_page_hides_gluten_free_by_default | PASS | New | AC-3: default page does not show the indication |
| GlutenFreeApiTest.test_ac4_api_detail_true | PASS | New | AC-4: API detail returns boolean True |
| GlutenFreeApiTest.test_ac4_api_detail_default_false | PASS | New | AC-4: API detail returns boolean False |
| GlutenFreeApiTest.test_ac4_api_listing_with_fields_param | PASS | New | AC-4: listing with `fields=gluten_free` returns the right boolean for each page |
| GlutenFreeDefaultAndMigrationTest.test_ac5_new_page_defaults_to_false | PASS | New | AC-5: new page without the field is False |
| GlutenFreeDefaultAndMigrationTest.test_ac5_model_field_default_is_false | PASS | New | AC-5: model field default is False |
| GlutenFreeDefaultAndMigrationTest.test_ac5_migration_is_single_add_field_with_false_default | PASS | New | AC-5: migration 0012 depends on 0011 and is a single AddField with default False |
| GlutenFreeMetaBlockRegressionTest.test_origin_type_ingredients_still_render_with_gluten_free | PASS | New | Origin, Type and Ingredients values still render in the meta block next to the gluten-free line |

## Regression report
| Existing test | Result | Classification | Notes |
|---|---|---|---|
| 11 tests from the baseline (base home page, SEO, sitemap and blog tests) | PASS | PASSING | Baseline run was 11 tests, OK. The full suite now runs 25 tests, all OK. |

## Coverage areas
Covered:
- AC-1: admin form field, edit view checkbox, saving checked and unchecked.
- AC-2 and AC-3: detail template for True, False and default.
- AC-4: API detail and listing, for both True and False.
- AC-5: model default, migration structure, and a new page defaulting to False.
- The existing Origin, Type and Ingredients rendering.

Not covered:
- A data-level migration test that applies 0011 to 0012 with pre-existing rows. AC-5 is verified through the migration structure, the model default and `makemigrations --check`, not by migrating a populated database.
- Draft and unpublished pages in the API.

## Implementation bugs found
None

## Non-blocking observations
- [note] A migration test that actually applies 0011 to 0012 with existing BreadPage rows (MigrationExecutor) would give a stronger AC-5 check.
