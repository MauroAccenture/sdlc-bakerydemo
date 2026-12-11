# QA review

## Verdict
REJECTED

## Regression verdict
CLEAN - no regressions. The full suite ran 24 tests with 0 failures. The 11 existing base/tests tests pass. sdlc/test-baseline.txt holds a traceback ("No module named 'django'"), not test results, so it is treated as empty. No failures exist in any file.

## Coverage audit
| Endpoint / scenario | Tested? | Test name |
|---|---|---|
| AC-1 model default False | Yes | test_ac1_model_default_is_false |
| AC-1 admin add view without field saves False | Yes | test_ac1_add_view_without_field_saves_false |
| AC-2 edit form contains gluten_free field | Yes | test_ac2_edit_form_contains_gluten_free_field |
| AC-2 edit + publish with checkbox gives True | Yes | test_ac2_edit_and_publish_with_checkbox_sets_true |
| AC-2 untick + publish gives False | Yes | test_ac2_edit_and_publish_without_checkbox_sets_false |
| AC-3 detail page shows label when True | Yes | test_ac3_detail_page_shows_label_when_true |
| AC-4 detail page hides label when False | Yes | test_ac4_detail_page_hides_label_when_false |
| AC-5 API detail True | Yes | test_ac5_api_detail_returns_true |
| AC-5 API detail default False | Yes | test_ac5_api_detail_returns_false_by_default |
| AC-5 API listing with fields=gluten_free | Yes | test_ac5_api_listing_exposes_field_on_request |
| API unknown id returns 404 | Yes | test_ac5_api_unknown_page_returns_404 |
| AC-6 migration 0011 to 0012 gives False for existing rows | Yes | test_ac6_existing_rows_get_false_after_migration |
| AC-6 load_initial_data runs without error | No | Not executed. The design only asks to assert it is unchanged (no edits). Informational. |
| AC-7 makemigrations --check | Yes | test_ac7_makemigrations_check_detects_no_changes |
| Runtime check (real app via `uv run ./manage.py migrate`) | FAILED | sdlc/runtime-check.md: "Failed to spawn: ./manage.py" at setup. Nothing was exercised at runtime. |

Code reviewer risk areas:
- Migration on existing rows: covered by the AC-6 test.
- Model, editor form, default, tick-and-publish: covered by the AC-1 and AC-2 tests.
- API detail includes the field: covered by the AC-5 tests.
- Template label shown only when True: covered by AC-3 and AC-4. The DOM position inside .bread-detail__meta and the unaffected Ingredients block are not asserted. Informational.
- makemigrations --check: covered by AC-7.
- manage.py runs through `uv run ./manage.py`: NOT covered. The runtime check failed and was not re-run.

## Test quality assessment
The tests are well structured. They use WagtailPageTestCase and verify body content (JSON values, rendered text, stored field values), not just status codes. Each test creates its own pages, and none depends on execution order. The migration test uses TransactionTestCase and migrates back to the leaf in tearDown, which keeps state clean. The AC-6 test is somewhat brittle because it hand-builds a raw BreadPage row (path, depth). The label test checks only the text, not DOM placement. The error-case coverage is adequate (E is at least 80%). The tests were run by the Tester through .venv binaries because `uv run` does not work in this environment.

## Gaps identified
- Informational: the load_initial_data part of AC-6 is not exercised.
- Informational: the label's placement inside .bread-detail__meta is not asserted.
- Informational: the AC-6 test depends on wagtailcore column requirements.
- Informational: no baseline was captured (the baseline file holds a traceback).
- Blocking: the runtime check is FAILED and no re-run confirms a fix. Tests passing do not replace this.

## Implementation bugs
- MAJOR/CRITICAL (unresolved): sdlc/runtime-check.md verdict FAILED. The setup step `uv run ./manage.py migrate --noinput` fails with "Failed to spawn: ./manage.py, No such file or directory". The Code reviewer raised this as a critical blocking finding and it is not resolved. The Coder's chmod +x diagnosis is unproven, because the error text does not match a permission problem. The Tester also reports that `uv run` fails in this environment. The real application has never been started with the migration applied, so the feature is unverified at runtime. The root cause (shebang, line endings, cwd or uv environment) must be found and the runtime check re-run until it passes.

## Recommendation
Do not merge yet. The tests are comprehensive and green (24/24), there are no regressions, and AC-1 to AC-7 are covered. However, the runtime check FAILED and the Code reviewer's critical finding is still open. Fix the cause of the manage.py spawn failure and get a passing runtime re-run. After that, re-submit for QA. Optionally add a load_initial_data smoke test and a DOM-position assertion for the label.
