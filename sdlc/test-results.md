# Test results

## Summary
Passed: 31 | Failed: 0 | Skipped: 0 | Duration: 2.614s

Command: `env DJANGO_SETTINGS_MODULE=bakerydemo.settings.test uv run python manage.py test` (from `app/`). The run found 31 tests: the 11 existing tests from the baseline plus 20 new ones. 18 of the 20 new tests carry an AC id in their name; the other two (origin/type/ingredients rendering and unknown id 404) are extra checks. Targeted run of `bakerydemo.breads`: 20 tests, OK. `ruff check .` and `ruff format --check .` are clean.

## Test cases
All new tests are in `bakerydemo/breads/tests/test_gluten_free.py`. All 20 passed in this run.

| Test | Status | New/Updated/Existing | Description |
|---|---|---|---|
| GlutenFreeModelTest.test_ac1_default_is_false_when_not_set | PASS | New | A page saved without the field has `gluten_free` False |
| GlutenFreeModelTest.test_ac1_field_default_is_false_and_not_nullable | PASS | New | Field default is False and the column is not nullable |
| GlutenFreeModelTest.test_ac2_true_value_persists | PASS | New | A True value is stored and read back |
| GlutenFreeEditorTest.test_ac1_field_panel_in_content_panels | PASS | New | `FieldPanel("gluten_free")` is in `content_panels` |
| GlutenFreeEditorTest.test_ac1_form_class_contains_gluten_free_field | PASS | New | The edit form class has an optional `gluten_free` field |
| GlutenFreeEditorTest.test_ac1_create_without_ticking_stores_false | PASS | New | Admin add view without the tick stores False |
| GlutenFreeEditorTest.test_ac2_create_with_gluten_free_ticked_stores_true | PASS | New | Admin add and publish with the tick stores True |
| GlutenFreeEditorTest.test_ac2_edit_and_publish_with_tick_stores_true | PASS | New | Admin edit and publish with the tick stores True |
| GlutenFreeEditorTest.test_ac2_edit_and_publish_without_tick_stores_false | PASS | New | Admin edit and publish without the tick resets to False |
| GlutenFreeDisplayTest.test_ac3_label_shown_inside_meta_block_when_true | PASS | New | The label appears after the `bread-detail__meta` marker |
| GlutenFreeDisplayTest.test_ac4_label_absent_when_false | PASS | New | No "Gluten free" text when False |
| GlutenFreeDisplayTest.test_origin_type_ingredients_still_render | PASS | New | Origin, Type and Ingredients still render alongside the label |
| GlutenFreeApiTest.test_ac5_detail_includes_true | PASS | New | The detail API returns `gluten_free` true |
| GlutenFreeApiTest.test_ac5_detail_includes_false | PASS | New | The detail API returns `gluten_free` false |
| GlutenFreeApiTest.test_ac5_list_with_fields_includes_gluten_free | PASS | New | The list API with `fields=gluten_free` includes the value per item |
| GlutenFreeApiTest.test_ac5_api_is_read_only | PASS | New | POST and PUT return 405 and the value is unchanged |
| GlutenFreeApiTest.test_unknown_page_id_returns_404 | PASS | New | An unknown id returns 404 |
| GlutenFreeMigrationTest.test_ac7_makemigrations_check_reports_no_changes | PASS | New | `makemigrations --check --dry-run` detects no changes |
| GlutenFreeMigrationTest.test_ac6_migration_0012_depends_on_0011_and_defaults_false | PASS | New | Migration 0012 depends on 0011 and adds a field with default False |
| GlutenFreeMigrationTest.test_ac6_migration_0012_is_latest_breads_leaf | PASS | New | 0012 is the single leaf of the breads migrations |

## Regression report
| Existing test | Result | Classification | Notes |
|---|---|---|---|
| 11 existing tests (base home page, SEO, sitemap, blog) | PASS | PASSING | All green in the full run; the baseline was also all green |

## Coverage areas
Covered: model default and persistence (AC-1, AC-2), the editor panel and form (AC-1, AC-2), the admin add and edit views with and without the tick (AC-1, AC-2), the detail page label shown and hidden (AC-3, AC-4), the Origin/Type/Ingredients rendering still present, the Pages API detail and list plus read-only and 404 (AC-5), and the migration graph and no pending changes (AC-6, AC-7).

Not covered:
- No test loads the demo fixture (`load_initial_data`), so the "demo data loads without error" clause of AC-6 is only covered indirectly by the build gate.
- No test applies migration 0012 to existing rows; AC-6 is checked through the field default and the migration structure.
- I did not run the runtime probes from sdlc/probes.json. Nothing was verified against a running server; the AC-5 checks use the Django test client only.

## Implementation bugs found
None

## Non-blocking observations
- [note] Add a test that runs `load_initial_data` and checks that the loaded bread pages have `gluten_free` False.
- [note] The AC-3 placement check only asserts that the label comes after the `bread-detail__meta` marker. It does not check that the label sits inside the block's closing tag.

A = 0
B = 0
All 31 tests pass (11 existing, 20 new), with lint clean and no pre-existing failures.
APPROVED
