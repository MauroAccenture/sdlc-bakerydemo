# Test results

## Summary
Passed: 35 | Failed: 0 | Skipped: 0 | Duration: 2.74s
(Full suite: `env DJANGO_SETTINGS_MODULE=bakerydemo.settings.test uv run python manage.py test`, run from `app/`. "Ran 35 tests in 2.740s - OK". The targeted run of `bakerydemo.breads.tests.test_gluten_free` ran 24 tests, all OK.)

## Test cases
The runner was not run in verbose mode, so it printed only counts. The rows below are the new or changed tests in `bakerydemo/breads/tests/test_gluten_free.py`. They are part of the 24 tests the runner reported as OK for that file and the 35 for the full suite.

| Test | Status | New/Updated/Existing | Description |
|---|---|---|---|
| GlutenFreeDisplayTest.test_ac1_title_followed_by_yes_when_true | Passed | New | AC-1: 200, "Gluten free" title followed directly by content "Yes". |
| GlutenFreeDisplayTest.test_ac2_title_followed_by_false_when_explicit_false | Passed | New (replaces test_ac4_label_absent_when_false) | AC-2: explicit False gives title followed by "false", and the "Yes" pattern is absent. |
| GlutenFreeDisplayTest.test_ac3_title_followed_by_false_when_default_not_set | Passed | New | AC-3: page created without the kwarg gives title followed by "false". |
| GlutenFreeDisplayTest.test_ac4_index_page_does_not_contain_gluten_free_text | Passed | New | AC-4: breads index returns 200 and has no "Gluten free" text. |
| GlutenFreeDisplayTest.test_ac2_false_block_sits_between_type_and_ingredients | Passed | New | With "false", Origin, Type and Ingredients still render (Narnia, Sourdoughish, Moonflour) in the order Origin, Type, Gluten free, Ingredients. |
| GlutenFreeDisplayTest.test_ac3_label_shown_inside_meta_block_when_true | Passed | Existing | Label inside the meta block when true. |
| GlutenFreeDisplayTest.test_origin_type_ingredients_still_render | Passed | Existing | Origin, Type, Ingredients and the label still render. |
| Remaining tests in test_gluten_free.py (model, editor, API, migration) | Passed | Existing | Unchanged. |

## Regression report
| Existing test | Result | Classification | Notes |
|---|---|---|---|
| GlutenFreeDisplayTest.test_ac4_label_absent_when_false | Removed | UPDATED | Design-mandated: it asserted the old behaviour. Replaced by the AC-2 test. |
| GlutenFreeDisplayTest.test_origin_type_ingredients_still_render | Pass | PASSING | Untouched. |
| GlutenFreeApiTest.* | Pass | PASSING | Untouched; API output unchanged. |
| All other tests in the suite | Pass | PASSING | 35 of 35 OK. |

Pre-existing failures: none. The baseline shows an OK run.

## Coverage areas
Covered:
- AC-1, AC-2, AC-3 and AC-4 with exact markup assertions: the title `<p>` followed by the content `<p>` with "Yes" or "false".
- Ordering and presence of Origin, Type and Ingredients next to the always-visible block.
- API, editor and model tests unchanged and passing.
- Lint: `ruff check` and `ruff format --check` pass on the modified test file.

Not covered:
- The runtime check against the running server (127.0.0.1:8100) was not run by me. AC-1 to AC-4 are verified only by the Django test client.
- There is no dedicated test of `load_initial_data` (demo fixtures). The design makes no fixture change, so it is only covered indirectly.
- The index template has no snapshot test. AC-4 is checked only by the absence of "Gluten free".

## Implementation bugs found
None

## Non-blocking observations
- [note] The lowercase literal "false" is intentional per the design, so I asserted it exactly. Product may later prefer "No".
- [note] The test runner output was not verbose, so the per-test status rows are inferred from the file's contents and the overall OK result, not from individual output lines.

A = 0
B = 0
All 35 tests pass (24 in test_gluten_free.py), the old absent-label test was replaced, and there are no pre-existing failures.
APPROVED
