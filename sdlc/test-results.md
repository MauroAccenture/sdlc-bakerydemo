# Test results

## Summary
Passed: 23 | Failed: 0 | Skipped: 0 | Duration: 2.184s
(Full suite: `env DJANGO_SETTINGS_MODULE=bakerydemo.settings.test .venv/bin/python manage.py test -v 2` in `app/`: "Ran 23 tests in 2.184s, OK".)

Build and lint, run in `app/` with the project venv: `ruff check bakerydemo/breads/tests` passed, `ruff format --check` passed. The Coder's gates (`manage.py check`, `makemigrations --check`) were reported clean in build-summary.md. The test-based AC-7 check also passed.

## Test cases
The 12 new tests in `bakerydemo/breads/tests/test_gluten_free.py` ran in a targeted run ("Ran 12 tests, OK") and again in the full suite (23 tests, OK).

| Test | Status | New/Updated/Existing | Description |
|---|---|---|---|
| test_ac1_new_bread_page_defaults_to_false | PASS | New | AC-1: a new BreadPage defaults to False |
| test_ac1_admin_add_form_without_field_stores_false | PASS | New | AC-1: the admin add form without the field stores False |
| test_ac2_edit_form_with_gluten_free_and_publish_stores_true | PASS | New | AC-2: the edit form with gluten_free=on and publish stores True and the page is live |
| test_edit_form_has_optional_gluten_free_boolean_field | PASS | New | The edit handler form has a BooleanField with required=False |
| test_ac3_detail_page_shows_label_when_true | PASS | New | AC-3: the label markup is shown when True |
| test_ac4_detail_page_hides_label_when_false | PASS | New | AC-4: no label when False |
| test_ac5_api_detail_returns_true | PASS | New | AC-5: the API detail returns true |
| test_ac5_api_detail_returns_false | PASS | New | AC-5: the API detail returns false |
| test_ac5_api_listing_fields_includes_gluten_free | PASS | New | AC-5: the listing with fields=gluten_free includes the field |
| test_ac5_api_write_methods_not_allowed | PASS | New | AC-5: POST and PATCH return 405 and the value is unchanged |
| test_ac6_existing_pages_get_false_after_migration | PASS | New | AC-6: a page that exists before 0012 has False after migrating |
| test_ac7_no_further_model_changes_detected | PASS | New | AC-7: makemigrations --check --dry-run does not raise SystemExit |
| test_homepage_renders, test_robots_txt_is_served, test_canonical_and_open_graph_tags, test_no_twitter_card_tags, test_sitemap_is_cached, test_blog_index_page_renders, test_get_posts_method, test_tag_filtering | PASS | Existing | Untouched tests, green |

## Regression report
| Existing test | Result | Classification | Notes |
|---|---|---|---|
| base tests (home, seo, sitemap) and blog tests (8 total) | PASS | PASSING | Untouched and green |

Pre-existing failures: none. The baseline file contained only an environment traceback (`No module named 'django'`) and no FAIL lines.

## Coverage areas
Covered:
- Model default (AC-1).
- Admin add and edit forms (AC-1, AC-2).
- Edit form field type (BooleanField, not required).
- Detail page label shown and hidden (AC-3, AC-4).
- Pages API detail, listing and write rejection (AC-5).
- Migration of existing rows (AC-6).
- No pending migrations (AC-7).

Not covered:
- The demo fixture load. The design says there are no fixture changes, and AC-6 is checked through the migration.
- A visual or CSS check.

## Implementation bugs found
None

## Non-blocking observations
- [note] The `test_ac6` migration test steps the database back to 0011 and forward again in a TransactionTestCase. It passed in the full suite alongside the other tests.

A = 0
B = 0
All 23 tests pass, including the 12 new gluten free tests for AC-1 to AC-7, and there are no regressions or pre-existing failures.
APPROVED
