# Test results

## Summary
Passed: 24 | Failed: 0 | Skipped: 0 | Duration: 2.4s

Command (run from app/): `env DJANGO_SETTINGS_MODULE=bakerydemo.settings.test .venv/bin/python manage.py test` -> Ran 24 tests, OK.
The 13 new tests were also run on their own with `manage.py test bakerydemo.breads -v 2` (Ran 13 tests, OK).
Lint and checks (using .venv binaries): `ruff check .` passed; `ruff format --check .` passed after formatting the new test file (48 files formatted); `manage.py check` found no issues.

## Test cases
| Test | Status | New/Updated/Existing | Description |
|---|---|---|---|
| GlutenFreeTest.test_ac1_model_default_is_false | PASS | New | AC-1: BreadPage created without a value has gluten_free False |
| GlutenFreeTest.test_ac1_add_view_without_field_saves_false | PASS | New | AC-1: admin add view POST without the field saves False (302) |
| GlutenFreeTest.test_ac2_edit_form_contains_gluten_free_field | PASS | New | AC-2: edit form contains name="gluten_free" |
| GlutenFreeTest.test_ac2_edit_and_publish_with_checkbox_sets_true | PASS | New | AC-2: edit POST with gluten_free=on and publish stores True |
| GlutenFreeTest.test_ac2_edit_and_publish_without_checkbox_sets_false | PASS | New | AC-2: unticked box on publish stores False |
| GlutenFreeTest.test_ac3_detail_page_shows_label_when_true | PASS | New | AC-3: live page with True returns 200 and contains "Gluten free" |
| GlutenFreeTest.test_ac4_detail_page_hides_label_when_false | PASS | New | AC-4: live page with False returns 200 and no "Gluten free" |
| GlutenFreeTest.test_ac5_api_detail_returns_true | PASS | New | AC-5: Pages API detail returns gluten_free true |
| GlutenFreeTest.test_ac5_api_detail_returns_false_by_default | PASS | New | AC-5: default page returns false in the API |
| GlutenFreeTest.test_ac5_api_listing_exposes_field_on_request | PASS | New | AC-5: listing with fields=gluten_free exposes the value |
| GlutenFreeTest.test_ac5_api_unknown_page_returns_404 | PASS | New | Unchanged error path: unknown page id returns 404 |
| GlutenFreeTest.test_ac7_makemigrations_check_detects_no_changes | PASS | New | AC-7: makemigrations --check --dry-run raises no SystemExit |
| GlutenFreeMigrationTest.test_ac6_existing_rows_get_false_after_migration | PASS | New | AC-6: row created at 0011 has gluten_free False after migrating to 0012 |
| 11 other tests in the suite (base/tests: home page, SEO, sitemap) | PASS | Existing | Untouched, green in the full run |

## Regression report
| Existing test | Result | Classification | Notes |
|---|---|---|---|
| base/tests (test_home_page, test_seo, test_sitemap), 11 tests | PASS | PASSING | Full suite: 24 tests, OK |

## Coverage areas
Covered: AC-1 to AC-7 (model default, admin add and edit, publish with and without the checkbox, template label shown and hidden, API detail and listing, unknown id 404, migration from 0011 to 0012 with an existing row, no pending migrations).
Not covered: the `load_initial_data` part of AC-6 is not executed by a test. The design says the command is unchanged, and the fixture was not modified. The "label sits inside .bread-detail__meta" placement is only checked by the label text, not by DOM position.

## Implementation bugs found
None

## Non-blocking observations
- [note] `uv run` fails in this environment ("Failed to spawn: ruff", "No module named 'django'"), so every command ran through `.venv/bin/*`. This is an environment problem, not a code defect.
- [note] sdlc/test-baseline.txt holds a Python traceback ("No module named 'django'"), not test results. No baseline was captured. The full suite has zero failures, so this did not affect classification.
- [note] The Coder changed the file mode of app/manage.py to executable (no content change), as stated in build-summary.md.
- [note] The AC-6 migration test depends on creating a raw BreadPage row with hand-set path and depth. It could break if wagtailcore adds required columns in a later version.
