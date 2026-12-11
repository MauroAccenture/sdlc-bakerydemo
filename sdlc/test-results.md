# Test results

## Summary
Passed: 27 | Failed: 0 | Skipped: 0 | Duration: 9.289s

Command (run from `app/`): `env DJANGO_SETTINGS_MODULE=bakerydemo.settings.test .venv/bin/python manage.py test`
Result: "Ran 27 tests ... OK". The runner was not run with `-v 2`, so the per-test rows below come from the count and the test file. The targeted run `manage.py test bakerydemo.breads` ran 16 tests, all OK. 16 new + 11 existing = 27.

## Test cases
All tests are in `bakerydemo/breads/tests/test_gluten_free.py` (16 tests, class `GlutenFreeTest`, all New).
| Test | Status | New/Updated/Existing | Description |
|---|---|---|---|
| test_ac1_new_bread_page_defaults_gluten_free_false | Passed | New | AC-1: model default is False |
| test_ac1_add_form_has_gluten_free_field_labelled | Passed | New | AC-1: add form field labelled "Gluten free" |
| test_ac1_post_without_checkbox_saves_false | Passed | New | AC-1: POST without checkbox saves False |
| test_ac2_post_with_checkbox_and_publish_saves_true | Passed | New | AC-2: add form with gluten_free=on and publish saves True and live |
| test_ac2_edit_form_tick_and_publish_sets_true | Passed | New | AC-2: edit form tick and publish sets True |
| test_ac3_detail_page_shows_label_when_true | Passed | New | AC-3: label rendered when True |
| test_ac3_label_sits_alongside_other_metadata | Passed | New | AC-3: label plus Origin, country and bread type still render |
| test_ac4_detail_page_hides_label_when_false | Passed | New | AC-4: no label when False |
| test_ac4_other_metadata_still_renders_without_label | Passed | New | AC-4: Origin still renders, no label |
| test_ac5_api_detail_returns_true | Passed | New | AC-5: API detail has `"gluten_free": true` |
| test_ac5_api_detail_returns_false_for_default | Passed | New | AC-5: API detail False by default |
| test_ac5_api_listing_accepts_gluten_free_field | Passed | New | AC-5: listing with `fields=gluten_free` returns the field per item |
| test_ac5_api_is_read_only | Passed | New | AC-5: POST rejected (403/405), value unchanged |
| test_ac6_migration_adds_field_with_false_default | Passed | New | AC-6: model and migration state default is False |
| test_ac6_migration_is_additive_and_depends_on_0011 | Passed | New | AC-6: single AddField operation, depends on 0011, default False |
| test_ac7_makemigrations_check_detects_no_changes | Passed | New | AC-7: makemigrations --check raises no SystemExit |

## Regression report
| Existing test | Result | Classification | Notes |
|---|---|---|---|
| The 11 existing tests in the suite | Passed | PASSING | Untouched and green in the full run |

sdlc/test-baseline.txt holds only a `ModuleNotFoundError: No module named 'django'` traceback (the baseline was captured with the wrong interpreter), so it lists no usable pre-existing failures. No failures occurred, so no classification was needed.

## Coverage areas
Covered: model default, editor add/edit form (field present, label, checked and unchecked), publish flow, detail page label shown and hidden, other metadata (Origin, Type) still rendering, API detail and listing, API read-only, migration structure (additive, dependency, default False), makemigrations --check.
Gate commands run with the app venv (`.venv/bin/*`): `ruff check bakerydemo/breads` passed, `ruff format --check bakerydemo/breads` passed (5 files), `manage.py check` found no issues, `makemigrations --check --noinput --dry-run` reported "No changes detected".
Not covered:
- Applying migration 0011 to 0012 over existing rows is not executed. The AC-6 tests check migration structure and state only. The AddField with `default=False` gives existing rows False by Django semantics.
- The demo fixture load is not tested directly. It is covered only indirectly through the full suite.
- Ingredients rendering is not asserted.
- No runtime check against a live server was run by me.

## Implementation bugs found
None

## Non-blocking observations
- [note] The runtime check failure is environmental. `app/` has no `pyproject.toml` or `uv.lock`, so `uv run` resolves to the parent project's venv, which has no django or ruff. The pipeline needs to point uv at `app/.venv` (for example `UV_PROJECT_ENVIRONMENT` or `VIRTUAL_ENV`). I cannot fix this from the test side. I ran the gate commands through `app/.venv/bin/*`, not through `uv run`, and all passed.
- [note] The Coder's `app/manage.py` mode change (chmod +x) has no content change, and I did not verify that it fixes the runtime spawn. The shebang is `#!/usr/bin/env python`, which needs a `python` on PATH. This needs confirmation by the pipeline, not by tests.
- [minor] sdlc/test-baseline.txt is a traceback and not a usable baseline.
- [note] An optional follow-up is a `MigrationExecutor` test that migrates breads from 0011 to 0012 with pre-existing rows, plus a demo-fixture load test.

## Verdict

A = 0
B = 0
All 27 tests pass (16 new, 11 existing) with no regressions. The runtime-check failure and the uv gate problem are environmental and are recorded as observations.
APPROVED
