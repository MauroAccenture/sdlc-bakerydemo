# QA review

## Verdict
REJECTED

## Regression verdict
CLEAN — no regressions

The full run was 27 tests with 0 failed. The 11 existing tests pass. sdlc/test-baseline.txt is only a `ModuleNotFoundError` traceback (captured with the wrong interpreter), so it lists no usable pre-existing failures. No failures occurred, so none needed classifying.

## Coverage audit
| Endpoint / scenario | Tested? | Test name |
|---|---|---|
| AC-1 model default False | Yes | test_ac1_new_bread_page_defaults_gluten_free_false |
| AC-1 add form field labelled "Gluten free" | Yes | test_ac1_add_form_has_gluten_free_field_labelled |
| AC-1 POST without checkbox saves False | Yes | test_ac1_post_without_checkbox_saves_false |
| AC-2 add form tick + publish saves True | Yes | test_ac2_post_with_checkbox_and_publish_saves_true |
| AC-2 edit form tick + publish sets True | Yes | test_ac2_edit_form_tick_and_publish_sets_true |
| AC-3 label shown when True | Yes | test_ac3_detail_page_shows_label_when_true, test_ac3_label_sits_alongside_other_metadata |
| AC-4 label hidden when False | Yes | test_ac4_detail_page_hides_label_when_false, test_ac4_other_metadata_still_renders_without_label |
| AC-5 API detail true | Yes | test_ac5_api_detail_returns_true |
| AC-5 API detail false by default | Yes | test_ac5_api_detail_returns_false_for_default |
| AC-5 API listing with fields=gluten_free | Yes | test_ac5_api_listing_accepts_gluten_free_field |
| AC-5 API read-only (write rejected) | Yes | test_ac5_api_is_read_only |
| AC-6 migration default False | Yes (structure and state only) | test_ac6_migration_adds_field_with_false_default |
| AC-6 migration additive, depends on 0011 | Yes | test_ac6_migration_is_additive_and_depends_on_0011 |
| AC-6 apply migration over existing rows | No (not executed) | none |
| AC-6 demo data load | Indirect only (full suite) | none |
| AC-7 makemigrations --check | Yes | test_ac7_makemigrations_check_detects_no_changes |
| Runtime check (real app, real requests) | FAILED | sdlc/runtime-check.md |

Code reviewer risk areas:
- 0012 migration on existing rows: structure tested only; see gaps.
- Demo data load: indirect only.
- Template label shown and hidden, with Origin and Type still rendering: covered. Ingredients rendering is not asserted.
- Pages API field and read-only behaviour: covered by tests, but not by a runtime probe.
- Editor form default and publish: covered.
- manage.py executable bit and startup path: not covered. This is the cause of the runtime failure.

Error cases: the design adds no new error paths. The only negative paths are the unticked checkbox, the False detail page and the read-only API, and all three are tested. E = 100%. F = 0.

## Test quality assessment
The tests are well structured. They use WagtailPageTestCase with an isolated site and index in setUpTestData, and each test creates its own slugs, so there is no order dependence. Assertions check the response content and the stored values (`assertIs` on the boolean, `assertContains` and `assertNotContains` on the rendered page, and the JSON body), not just status codes. The editor tests go through the real admin add and edit views. The tests use no mocks. The weakness is the AC-6 migration tests. They inspect migration structure and project state, but they never apply 0011 to 0012 over pre-existing rows. The label-absence check uses a substring match on "Gluten free", which is acceptable here. The Tester did not run with `-v 2`, so per-test results are inferred from the count.

## Gaps identified
- The runtime check FAILED and nothing was verified against a live app (see Implementation bugs).
- No MigrationExecutor test migrates 0011 to 0012 over existing rows (informational).
- No direct test loads the demo fixture or runs `load_initial_data` (informational).
- Ingredients rendering is not asserted (informational).
- sdlc/test-baseline.txt is a traceback and not a usable baseline (informational).
- The `app/manage.py` mode change is outside the design scope and unverified (informational; also a code-review finding).
- The gate commands were run through `app/.venv/bin/*`, not `uv run`, because `uv run` resolves to a parent venv that has no django or ruff (informational).

Required before approval: re-run the pipeline once the runtime setup is fixed and obtain a PASSED runtime check. No new tests are required of the Tester.

## Implementation bugs
- BLOCKING (critical, kept as rated by the Code Reviewer): the runtime check FAILED with `uv run ./manage.py migrate --noinput` -> `Failed to spawn: ./manage.py (No such file or directory)`.
  - The Tester treats this as environmental. The cause is probably the shebang `#!/usr/bin/env python`, with no `python` on PATH, or the `uv` project resolution.
  - Either way, the migration, the detail page and the API field were never run on a live app. The code review is REJECTED with this critical finding still open, and I can't override an unresolved blocking review finding.
  - Fix: make the runtime setup work (use `python manage.py`, or point uv at `app/.venv`), confirm the runtime check passes, and either revert or justify the out-of-scope `manage.py` mode change.
- The `manage.py` mode change and the gate commands that could not run via `uv run` are major code-review findings. They are tied to the same environment problem.

## Recommendation
Do not merge yet. The test suite is adequate for the feature: 27 of 27 pass, there are no regressions, and every acceptance criterion has a test. But the runtime check FAILED and the code review is REJECTED with a critical finding open. Without a passing runtime check, the migration, the page rendering and the API field are unverified on a running application. Fix the runtime setup, then re-run the runtime check and the code review. An approval should follow if both pass and the suite stays green. Adding a MigrationExecutor test over existing rows would be a worthwhile but optional improvement.
