# QA review

## Verdict
REJECTED

## Regression verdict
CLEAN — no regressions.
The Tester reports 23/23 passing, including the 8 untouched existing tests (base and blog). No REGRESSION-classified failures. sdlc/test-baseline.txt holds only an environment traceback (`No module named 'django'`) and no FAIL lines, so it is treated as empty. No failures exist in any file, so nothing needs excluding.

## Runtime check
Verdict: FAILED. The setup step `uv run ./manage.py migrate --noinput` raised `ModuleNotFoundError: No module named 'django'`. No probes ran. The real application was never started, so the migration on a real database (AC-6), the API field (AC-5) and the detail page (AC-3/AC-4) were not verified at runtime. The code review also lists this as a CRITICAL blocking finding, and it is still unresolved.

## Coverage audit
| Endpoint / scenario | Tested? | Test name |
|---|---|---|
| AC-1 model default False | Yes | test_ac1_new_bread_page_defaults_to_false |
| AC-1 admin add form without the field stores False | Yes | test_ac1_admin_add_form_without_field_stores_false |
| AC-2 edit form with gluten_free=on and publish stores True, page live | Yes | test_ac2_edit_form_with_gluten_free_and_publish_stores_true |
| Edit form field is an optional BooleanField | Yes | test_edit_form_has_optional_gluten_free_boolean_field |
| AC-3 label shown when True | Yes | test_ac3_detail_page_shows_label_when_true |
| AC-4 label hidden when False | Yes | test_ac4_detail_page_hides_label_when_false |
| AC-5 API detail true | Yes | test_ac5_api_detail_returns_true |
| AC-5 API detail false | Yes | test_ac5_api_detail_returns_false |
| AC-5 API listing with fields=gluten_free | Yes | test_ac5_api_listing_fields_includes_gluten_free |
| AC-5 POST/PATCH return 405 | Yes | test_ac5_api_write_methods_not_allowed |
| AC-6 migration sets existing rows to False | Yes (test) | test_ac6_existing_pages_get_false_after_migration |
| AC-6 on a real database / demo data load | No (runtime check FAILED) | n/a |
| AC-7 makemigrations --check is clean | Yes | test_ac7_no_further_model_changes_detected |
| Design section 7: no new error paths; 405 on writes | Yes | test_ac5_api_write_methods_not_allowed |
| Wagtail-default 404 for an unknown id | No (framework behaviour, not feature-owned) | n/a |
| Code-review risks (migration, makemigrations check, API, template, editor form) | Covered in the Test cases table | see above |

F = 0 (every design-mandated flow has a test). E = 100% of the feature's error paths are covered (the only new one is the 405 write rejection).

## Test quality assessment
The tests are well structured. They assert on response content and stored values, not just status codes. AC-4 checks both the markup and the bare "Gluten free" text, which guards against false positives. Test data is built per test, and each test class uses TestCase/TransactionTestCase, so state is reset and no test depends on execution order. Mocking is not used, which is appropriate. The AC-6 test uses the real MigrationExecutor and ran green alongside the other tests. Everything above rests on the Tester's reported results. They ran with `.venv/bin/python`, not the pipeline's `uv run`, and the pipeline's own runtime check could not import Django.

## Gaps identified
- The runtime check FAILED because of an environment problem (`uv run` did not resolve the project dependencies). Nothing was verified against the running app. AC-3, AC-4, AC-5 and AC-6 are verified only by the test suite.
- The tests and the Coder's gates ran with `.venv/bin/*`, not the pipeline's `uv run` commands. The pipeline's own gate is unconfirmed (code review, minor).
- No test for the demo fixture load (`load_initial_data`). The design says no fixture changes, but the AC-6 "demo data loads without error" clause is only indirectly covered.
- No test for the Wagtail-default 404 on an unknown page id (informational).

## Implementation bugs
- CRITICAL (blocking): the runtime check FAILED (`ModuleNotFoundError: No module named 'django'` in `uv run ./manage.py migrate --noinput`). Per the rules, a FAILED runtime check counts as an implementation bug even when every test passes. The code review reached the same verdict and has not been resolved. I cannot override it. The cause is most likely environmental, but that is unproven. The Tester's "A = 0 / APPROVED" self-assessment does not account for this failure.

B = 1.

## Recommendation
Do not merge yet. The tests are comprehensive and cover AC-1 to AC-7 with no regressions (R = CLEAN, F = 0, E = 100%). However, the runtime check FAILED and the blocking code-review finding is unresolved, so B > 0. Fix the environment so `uv run` resolves the project dependencies (re-install `requirements/development.txt` into `app/.venv`). Then re-run the runtime check until it passes, including migration 0012 on a real database. After that, re-run the QA review. No new tests are required unless the runtime check exposes a defect.
