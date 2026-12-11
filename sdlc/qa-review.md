# QA review

## Verdict
REJECTED

## Regression verdict
CLEAN — no regressions. All 11 existing tests pass in the full run (24 total = 11 existing + 13 new). sdlc/test-baseline.txt holds only a ModuleNotFoundError traceback, so it is effectively empty. No failures occurred, so the empty-baseline rule does not change the result.

## Coverage audit
| Endpoint / scenario | Tested? | Test name |
|---|---|---|
| AC-1 model default False | Yes | test_ac1_new_bread_page_defaults_gluten_free_false |
| AC-1 add form has field labelled "Gluten free" | Yes | test_ac1_add_form_has_gluten_free_field_labelled |
| AC-1 POST without checkbox saves False | Yes | test_ac1_post_without_checkbox_saves_false |
| AC-2 POST with checkbox and publish saves True | Yes | test_ac2_post_with_checkbox_and_publish_saves_true |
| AC-2 edit form tick and publish | Yes | test_ac2_edit_form_tick_and_publish_sets_true |
| AC-3 label shown when True | Yes | test_ac3_detail_page_shows_label_when_true |
| AC-4 label hidden when False | Yes | test_ac4_detail_page_hides_label_when_false |
| AC-5 API detail true | Yes | test_ac5_api_detail_returns_true |
| AC-5 API detail false by default | Yes | test_ac5_api_detail_returns_false_for_default |
| AC-5 API listing with fields=gluten_free | Yes | test_ac5_api_listing_accepts_gluten_free_field |
| AC-5 API read-only | Yes | test_ac5_api_is_read_only |
| AC-6 migration field default False | Yes (migration state only) | test_ac6_migration_adds_field_with_false_default |
| AC-6 migration applied to pre-existing rows / demo data loads | Partial (not exercised) | none |
| AC-7 makemigrations --check | Yes | test_ac7_makemigrations_check_detects_no_changes |
| Runtime check (real app, real requests) | FAILED | sdlc/runtime-check.md: `uv run ./manage.py migrate --noinput` failed with "Failed to spawn: ./manage.py" |

Code reviewer risk areas:
- Migration on existing rows: partial (state default only).
- Demo data load: not tested directly.
- Template label and the other metadata still rendering: label shown and hidden are tested. Origin, Type and Ingredients are not asserted.
- API field and read-only: covered.
- Editor form: covered.
- manage.py mode and startup path: not covered, and the runtime check failed.

## Test quality assessment
The tests are well structured. They use WagtailPageTestCase with setUpTestData for the site and index, and a fresh superuser per test. Each test builds its own pages with unique slugs, so there is no order dependence. Assertions check stored values with assertIs, the form field label, rendered content, and the JSON body, not just status codes. The API read-only test checks the value is unchanged. The AC-6 test checks only migration state and does not apply the migration to existing rows (the Tester notes this). Nothing is over-mocked.

## Gaps identified
- The runtime check FAILED and nothing was verified against the running app. The migration, the detail page and the API were never exercised at runtime. This remains unverified.
- The pipeline gate commands (uv run ruff, manage.py check, makemigrations --check) were not run through uv. `uv run` resolves to a parent venv. The Tester used app/.venv instead.
- The code review verdict is REJECTED with an unresolved critical finding (runtime check) and two major findings (the unplanned manage.py mode change, and the gate environment). I cannot override these.
- Informational: no test migrates 0011 to 0012 over existing rows (AC-6).
- Informational: no test loads the demo fixture.
- Informational: no assertion that Origin, Type and Ingredients still render.
- Informational: the baseline file is a traceback, not a usable baseline.

Actions required:
1. Fix the runtime or startup environment (for example python manage.py, or point uv at app/.venv) and re-run until sdlc/runtime-check.md is PASSED.
2. Confirm the manage.py mode change fixes the invocation, or revert it.
3. Re-run the pipeline gate commands and report them.
4. Optionally add a migration-over-existing-rows test for AC-6.

## Implementation bugs
- [CRITICAL, per the code review] The runtime check FAILED. The app could not be started, so the feature was not verified at runtime. The cause is environmental (./manage.py could not be spawned, and uv run resolves to the wrong venv). I did not downgrade it, because the review's critical finding is still open.
- [MAJOR, per the code review] The unplanned app/manage.py mode change is unverified as a fix.
- [MAJOR, per the code review] The build, lint and makemigrations gate did not run through uv.

B > 0.

## Recommendation
Do not merge yet. The 13 new tests are good quality and cover AC-1 to AC-7 well, and there are no regressions (R = CLEAN, F = 0, E = 100% because this change adds no new error paths). However, the runtime check FAILED and the code review's critical and major findings are unresolved, so B > 0. Fix the runtime environment, get a PASSED runtime check and a passing gate, then re-submit for QA.
