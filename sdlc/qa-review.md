# QA review

## Verdict
REJECTED

## Regression verdict
CLEAN: no regressions. The 8 base tests and 3 blog tests pass and are classified PASSING. sdlc/test-baseline.txt holds only an environment traceback and no FAIL lines, so there are no pre-existing test failures to exclude.

## Coverage audit
| Endpoint / scenario | Tested? | Test name |
|---|---|---|
| AC-1 model default False | Yes | test_ac1_new_bread_page_defaults_to_false |
| AC-1 admin add form without field stores False | Yes | test_ac1_admin_add_form_without_field_stores_false |
| AC-2 edit form gluten_free=on and publish stores True and live | Yes | test_ac2_edit_form_with_gluten_free_and_publish_stores_true |
| Edit form field is BooleanField with required=False | Yes | test_edit_form_has_optional_gluten_free_boolean_field |
| AC-3 label shown when True | Yes | test_ac3_detail_page_shows_label_when_true |
| AC-4 label hidden when False | Yes | test_ac4_detail_page_hides_label_when_false |
| AC-5 API detail true | Yes | test_ac5_api_detail_returns_true |
| AC-5 API detail false | Yes | test_ac5_api_detail_returns_false |
| AC-5 API listing with fields=gluten_free | Yes | test_ac5_api_listing_fields_includes_gluten_free |
| AC-5 POST/PATCH return 405 | Yes | test_ac5_api_write_methods_not_allowed |
| AC-6 migration on existing rows gives False | Yes | test_ac6_existing_pages_get_false_after_migration |
| AC-6 demo fixture loads | Yes | test_ac6_demo_fixture_loads_and_bread_pages_default_to_false |
| AC-7 makemigrations --check | Yes | test_ac7_no_further_model_changes_detected |
| Runtime check (default entrypoint, migrate and real requests) | No, FAILED | setup step `uv run ./manage.py migrate --noinput` raised ModuleNotFoundError: django |

Code reviewer risk areas:
- Migration on existing rows and demo load: covered by the two AC-6 tests.
- makemigrations --check: covered by the AC-7 test.
- Pages API detail and listing: covered by the AC-5 tests.
- Template label shown and hidden: covered by the AC-3 and AC-4 tests. Unchanged Origin/Type/Ingredients rendering is only indirectly covered.
- Editor form: covered by the AC-1 and AC-2 tests.

The design has no section 7 error paths. The only error behaviour (405 on writes) is tested, so E = 100%.

## Test quality assessment
The tests are well targeted. They assert body content (markup, JSON booleans, stored values) rather than only status codes. Isolation is sound: Django TestCase transactions, and a TransactionTestCase for the migration test. No test depends on the order of the others. The migration test uses the real MigrationExecutor, and the fixture test loads the real demo fixture. Weak spots: the label check for the unchanged meta fields is indirect. Every result comes from `.venv/bin/python`. The project's own command (`uv run`) fails here, and nothing was run against a live server.

## Gaps identified
- The runtime check FAILED (see Implementation bugs). Nothing was verified against a running application, and migration 0012 was not applied on a real database outside the test runner.
- The official test command (`uv run ...`) could not be reproduced. Results rely on `.venv/bin/python`.
- There is no test for the Wagtail-default 404 on an unknown page id (minor, framework behaviour).
- There is no explicit assertion that Origin/Type/Ingredients still render (minor).
- The Tester's per-test `ok` markers were partly hidden by interleaved log lines. The overall OK with 24 tests covers them.

## Implementation bugs
- [CRITICAL, re-stated from the runtime check and the code review] The runtime check verdict is FAILED. The setup step `uv run ./manage.py migrate --noinput` fails with `ModuleNotFoundError: No module named 'django'`. The Code reviewer rejected on this and the finding is unresolved. The Tester attributes it to the environment (`uv run` does not resolve the project venv), but that is not proven. Until the runtime check passes, the migration, the API field and the detail page are unverified on a live app. I will not override an unresolved blocking review finding. This is not a feature code defect. The fix is to repair the environment (`uv pip install -r requirements/development.txt` in `app/`) and re-run the runtime check.

## Recommendation
Do not merge yet. The regression gate is clean, all design-mandated flows are covered, error-case coverage is 100%, and the demo fixture gap from the earlier review is now closed. However, the runtime check FAILED and the code review blocking finding is unresolved, so B > 0. Fix the environment so `uv run` resolves Django, re-run the runtime check and the official test command, and confirm they pass. Then re-submit for review. No new tests are required.
