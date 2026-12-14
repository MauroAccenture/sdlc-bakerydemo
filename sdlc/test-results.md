# Test results

## Summary
Passed: 24 | Failed: 0 | Skipped: 0 | Duration: 3.8s

Command (run from `app/`): `env DJANGO_SETTINGS_MODULE=bakerydemo.settings.test .venv/bin/python manage.py test -v 2` -> `Ran 24 tests in 3.825s` / `OK`.
The `uv run` form of the command could not be used in this environment: `uv run` failed with `ModuleNotFoundError: No module named 'django'` and `Failed to spawn: ruff`. The project venv interpreter was used instead. `.venv/bin/ruff check .` passed and `.venv/bin/ruff format --check .` reported 48 files already formatted.

## Test cases
All feature tests are in `bakerydemo/breads/tests/test_gluten_free.py` and ran in the final full run. The runner interleaved INFO log lines with some result lines, so the per-test `ok` marker was not visible for every test. The run's final `OK` with 24 tests and 0 failures covers them.

| Test | Status | New/Updated/Existing | Description |
|---|---|---|---|
| test_ac1_new_bread_page_defaults_to_false | Passed | New | AC-1: a new BreadPage has gluten_free False |
| test_ac1_admin_add_form_without_field_stores_false | Passed | New | AC-1: admin add form without the field stores False |
| test_ac2_edit_form_with_gluten_free_and_publish_stores_true | Passed | New | AC-2: edit form with gluten_free=on and publish stores True and the page is live |
| test_edit_form_has_optional_gluten_free_boolean_field | Passed | New | Edit form has a BooleanField with required=False |
| test_ac3_detail_page_shows_label_when_true | Passed | New | AC-3: label markup is rendered when True |
| test_ac4_detail_page_hides_label_when_false | Passed | New | AC-4: no label markup and no "Gluten free" text when False |
| test_ac5_api_detail_returns_true | Passed | New | AC-5: API detail returns gluten_free true |
| test_ac5_api_detail_returns_false | Passed | New | AC-5: API detail returns gluten_free false |
| test_ac5_api_listing_fields_includes_gluten_free | Passed | New | AC-5: API listing with fields=gluten_free |
| test_ac5_api_write_methods_not_allowed | Passed | New | AC-5: POST and PATCH return 405 and the value is unchanged |
| test_ac6_demo_fixture_loads_and_bread_pages_default_to_false | Passed | New | AC-6: the demo fixture bakerydemo.json loads and no bread has gluten_free True. Addresses the previous QA gap on demo data loading |
| test_ac6_existing_pages_get_false_after_migration | Passed | New | AC-6: migrate 0011 to 0012 with MigrationExecutor leaves existing pages False |
| test_ac7_no_further_model_changes_detected | Passed | New | AC-7: makemigrations --check --dry-run does not raise SystemExit |
| 8 base tests (home page, seo, sitemap) and 3 blog tests | Passed | Existing | Untouched, green |

## Regression report
| Existing test | Result | Classification | Notes |
|---|---|---|---|
| bakerydemo.base.tests (8 tests) | Pass | PASSING | Untouched |
| bakerydemo.blog.tests (3 tests) | Pass | PASSING | Untouched |

## Coverage areas
Covered: the model default, the admin add form and edit form, the editor form field type, the detail page label shown and hidden, the Pages API detail and listing, the 405 on writes, the migration on existing rows, the demo fixture load, and the makemigrations check.
Not covered: the Wagtail-default 404 for an unknown page id (framework behaviour), and a run against a live server. The pipeline runtime check failed earlier because `uv run` could not resolve Django. See the observations below.

## Implementation bugs found
None

## Non-blocking observations
- [minor] `uv run` does not resolve the project dependencies in this environment (`No module named 'django'`, `Failed to spawn: ruff`). All results above come from `.venv/bin/python`. The `sdlc/test-baseline.txt` file contains only this environment traceback and no FAIL lines. The cause is the environment, not the feature code. Re-running `uv pip install -r requirements/development.txt` in `app/` should fix it. Nothing was verified against a running server.
- [note] No test for the Wagtail-default 404 on an unknown page id.
