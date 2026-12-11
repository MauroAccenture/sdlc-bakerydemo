# QA review

## Verdict
REJECTED

## Regression verdict
CLEAN — no regressions

The Tester reports 24 passed and 0 failed. The existing base and blog tests all pass. sdlc/test-baseline.txt holds a traceback ("No module named 'django'"), not test results, so it counts as empty. There are no failures, so there is nothing to classify as a regression.

## Coverage audit
Runtime check verdict: FAILED. The only probe was setup `uv run ./manage.py migrate --noinput`, which failed with "Failed to spawn: ./manage.py". The application was never started and no HTTP probe was sent.

| Endpoint / scenario | Tested? | Test name |
|---|---|---|
| AC-1 model default is False | Yes | test_ac1_model_default_is_false |
| AC-1 add view without the field saves False | Yes | test_ac1_add_view_without_field_saves_false |
| AC-2 edit form contains the gluten_free field | Yes | test_ac2_edit_form_contains_gluten_free_field |
| AC-2 tick and publish sets True | Yes | test_ac2_edit_and_publish_with_checkbox_sets_true |
| AC-2 untick and publish sets False (extra) | Yes | test_ac2_edit_and_publish_without_checkbox_sets_false |
| AC-3 label shown when True | Yes | test_ac3_detail_page_shows_label_when_true |
| AC-4 label hidden when False | Yes | test_ac4_detail_page_hides_label_when_false |
| AC-5 API detail returns true | Yes | test_ac5_api_detail_returns_true |
| AC-5 API detail returns false by default | Yes | test_ac5_api_detail_returns_false_by_default |
| AC-5 API listing with fields=gluten_free (extra) | Yes | test_ac5_api_listing_exposes_field_on_request |
| AC-5 unknown page id returns 404 (error case) | Yes | test_ac5_api_unknown_page_returns_404 |
| AC-6 existing rows get False after migration 0011 to 0012 | Yes | test_ac6_existing_rows_get_false_after_migration |
| AC-6 load_initial_data unchanged | Not by a test | The design only requires no edits to it. The Tester lists this as not covered. |
| AC-7 makemigrations --check reports no changes | Yes | test_ac7_makemigrations_check_detects_no_changes |
| Runtime: app starts, migrate runs, real requests | No | The runtime check FAILED at setup |

Code review risk areas:
- Migration on existing rows: covered by the AC-6 test.
- Editor form, default False, tick and publish: covered by the AC-1 and AC-2 tests.
- API detail includes gluten_free: covered by the AC-5 tests.
- Label only when True: covered by the AC-3 and AC-4 tests. The Ingredients block is not asserted separately, which is informational.
- makemigrations --check: covered by the AC-7 test.
- manage.py runs through `uv run ./manage.py`: NOT covered. The runtime check FAILED and was not re-run.

Error cases: the design's testing strategy has few explicit error cases. The unknown API id (404) is tested. Every AC-based failure path (unticked box, False label hidden) is also tested. E is about 100%.

F = 0. Every flow the design requires has a passing test.

## Test quality assessment
The tests are well structured. They use WagtailPageTestCase with per-class fixtures and a helper that creates each page with its own slug, so the tests do not depend on each other. Assertions check actual values with `assertIs` and check the response body (`assertContains`, `assertNotContains`, JSON field values), not only status codes. The migration test uses TransactionTestCase and restores the schema to the leaf nodes in tearDown, so state is reset. Nothing is over-mocked.

Weaknesses, all minor:
- The AC-6 test hand-builds a raw BreadPage row, so it depends on the wagtailcore column requirements.
- The label's position inside `.bread-detail__meta` is not asserted.
- There is no `load_initial_data` smoke test.
- The Tester listed by name only 10 of the 24 results (the filtered verbose output). The rest are counted in the OK total.

## Gaps identified
- The runtime check FAILED and has not been re-run. The feature is unverified against the live application. The Tester ran its suite through app/.venv, because `uv run` resolves to a different environment (/home/maurodidio/ai-native-sdlc/.venv). That is why `uv run ./manage.py` cannot work as the pipeline invokes it.
- The code review verdict is REJECTED with an unresolved critical finding, the same runtime failure. It cannot be overridden here.
- No `load_initial_data` smoke test (informational).
- No DOM-position assertion for the label (informational).
- The Ingredients block is not asserted unaffected (informational).
- The test baseline file is a traceback and gives no usable baseline (informational).

## Implementation bugs
- [MAJOR] The runtime check FAILED: `uv run ./manage.py migrate --noinput` gives "Failed to spawn: ./manage.py". The cause is not established. Evidence from the Tester and the baseline traceback: manage.py's shebang `#!/usr/bin/env python` runs an interpreter without Django, and `uv run` resolves to the wrong environment. The Coder's chmod +x on manage.py is unconfirmed by any re-run. The application's migration and requests were never exercised at runtime, so the acceptance criteria are unverified there. I rate it major rather than critical because the same code passes the full suite, `manage.py check` and `makemigrations --check` through app/.venv. It still blocks approval, because a FAILED runtime check is an implementation bug under the QA rules and the code review's critical finding on it is unresolved.

B = 1.

## Recommendation
Do not merge yet. R is CLEAN, F is 0 and E is above 80%, and the tests are of good quality. B is 1, because the runtime check is FAILED and the code review's critical finding about it is still open. Fix the cause (make `uv run` resolve to app/.venv, or correct the manage.py shebang or invocation) and re-run the runtime check until it passes. The Tester should then record the result. Optional additions are a `load_initial_data` smoke test and a label position assertion. Once the runtime check passes and the review is cleared, this should be approvable with no new tests required.
