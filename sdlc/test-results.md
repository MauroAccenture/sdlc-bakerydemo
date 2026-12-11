# Test results

## Summary
Passed: 24 | Failed: 0 | Skipped: 0 | Duration: 3.743s

Command (from `app/`): `env DJANGO_SETTINGS_MODULE=bakerydemo.settings.test .venv/bin/python manage.py test`
Targeted run of `bakerydemo.breads`: 13 tests, OK (1.486s).
Build and lint checks: `ruff check bakerydemo/breads` passed, `ruff format --check bakerydemo/breads` passed (5 files already formatted), `manage.py makemigrations --check --noinput --dry-run` reported "No changes detected", `manage.py check` reported no issues.

## Test cases
All in `bakerydemo/breads/tests/test_gluten_free.py` (class `GlutenFreeTest`). All are New and passed.

| Test | Status | New/Updated/Existing | Description |
|---|---|---|---|
| test_ac1_new_bread_page_defaults_gluten_free_false | PASS | New | AC-1: a page created without the field has `gluten_free` False |
| test_ac1_add_form_has_gluten_free_field_labelled | PASS | New | AC-1: the add form has a `gluten_free` field labelled "Gluten free" |
| test_ac1_post_without_checkbox_saves_false | PASS | New | AC-1: POST without the checkbox and publish saves False |
| test_ac2_post_with_checkbox_and_publish_saves_true | PASS | New | AC-2: POST with `gluten_free=on` and publish saves True and the page is live |
| test_ac2_edit_form_tick_and_publish_sets_true | PASS | New | AC-2: the edit form has the field; ticking it and publishing stores True |
| test_ac3_detail_page_shows_label_when_true | PASS | New | AC-3: the detail page contains "Gluten free" when True |
| test_ac4_detail_page_hides_label_when_false | PASS | New | AC-4: the detail page does not contain "Gluten free" when False |
| test_ac5_api_detail_returns_true | PASS | New | AC-5: API detail returns `gluten_free` true |
| test_ac5_api_detail_returns_false_for_default | PASS | New | AC-5: API detail returns false for a default page |
| test_ac5_api_listing_accepts_gluten_free_field | PASS | New | AC-5: the listing with `fields=gluten_free` returns the field per item |
| test_ac5_api_is_read_only | PASS | New | AC-5: POST to the API is rejected (403/405) and the value is unchanged |
| test_ac6_migration_adds_field_with_false_default | PASS | New | AC-6: the model field default and the 0012 migration state field default are False |
| test_ac7_makemigrations_check_detects_no_changes | PASS | New | AC-7: `makemigrations --check --dry-run` raises no SystemExit |

## Regression report
| Existing test | Result | Classification | Notes |
|---|---|---|---|
| All 11 existing tests (base, blog) | PASS | PASSING | Untouched and green in the full run (24 total = 11 existing + 13 new) |

## Coverage areas
Covered: model default (AC-1), editor add and edit form field and label, POST with and without the checkbox (AC-1, AC-2), detail page label shown and hidden (AC-3, AC-4), Pages API detail, list and read-only behaviour (AC-5), migration field default and no pending model changes (AC-6, AC-7).
Not covered: applying the migration to rows that already exist (AC-6 is checked through the migration state default only), and loading the demo fixture (covered only to the extent the full suite passes; no test loads it).

## Implementation bugs found
None

## Non-blocking observations
- [note] `sdlc/test-baseline.txt` holds a traceback (`ModuleNotFoundError: No module named 'django'`) and no test results, so the baseline is effectively empty. The full suite had no failures, so this did not affect classification.
- [minor] `uv run` from `app/` resolves to the parent project's venv (no `pyproject.toml` in `app/`), as the build summary says. I ran everything with `app/.venv/bin/python` and `app/.venv/bin/ruff` instead. The pipeline's `uv run` gate commands were not run.
- [note] A test that applies migration 0012 to pre-existing rows (migrate to 0011, create rows, migrate to 0012) could be added for AC-6.

## Criterion references
AC-1 to AC-7 are referenced in the test names and in the comments above each test in `test_gluten_free.py`.

A = 0
B = 0
All 13 new gluten_free tests pass and the full suite of 24 tests is green, with no regressions.
APPROVED
