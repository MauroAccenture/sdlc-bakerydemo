# QA review

## Verdict
APPROVED

## Regression verdict
CLEAN — no regressions

Baseline lists 11 tests, all OK (no pre-existing failures). Full suite: 25 run, 25 passed (11 existing + 14 new). Regression report shows all existing tests PASSING.

## Coverage audit
| Endpoint / scenario | Tested? | Test name |
|---|---|---|
| AC-1 model default False | Yes | test_ac1_model_field_defaults_to_false |
| AC-1 edit form checkbox present, unchecked | Yes | test_ac1_edit_form_has_unchecked_checkbox |
| AC-1 edit form checked when GF | Yes | test_ac1_edit_form_checkbox_checked_when_page_is_gluten_free |
| AC-1 add form unchecked by default | Yes | test_ac1_add_form_checkbox_unchecked_by_default |
| AC-2 label shown when GF | Yes | test_ac2_detail_page_shows_label_when_gluten_free |
| AC-3 label hidden when not GF | Yes | test_ac3_detail_page_hides_label_when_not_gluten_free |
| AC-4 API detail true | Yes | test_ac4_api_detail_returns_true |
| AC-5 API detail false | Yes | test_ac5_api_detail_returns_false |
| API list includes field | Yes | test_api_list_includes_gluten_free_field; runtime probe api-bread-list-gluten-free-field (PASS) |
| API unpublished page 404 | Yes | test_api_unpublished_page_returns_404 |
| API unknown field 400 | Yes (runtime only) | runtime probe api-bread-unknown-field-error (PASS) |
| AC-6 default False and renders | Yes | test_ac6_page_created_without_value_is_false_and_renders |
| AC-6 makemigrations --check | Yes | test_ac6_no_pending_model_changes |
| AC-6 migration depends on 0011 | Yes | test_ac6_migration_0012_depends_on_0011 |
| Existing meta blocks still render (code-review risk) | Yes | test_origin_type_ingredients_and_label_render_together |
| Fixtures / load_initial_data (code-review risk) | Yes | runtime check setup step load_initial_data PASS |
| Migration reverse (code-review risk) | No | informational only |

Runtime check verdict: PASSED (migrate, load_initial_data, web start, 2 API probes).

Error cases: the design's error handling is minimal (unpublished page 404, unknown field 400); both are exercised (404 by unit test, 400 by runtime probe). E = 100%.

## Test quality assessment
Tests are isolated: each test builds its own page tree in setUp inside Django TestCase transactions, so state is rolled back. Assertions check response bodies (label text, JSON boolean values with assertIs, form field type, widget and value), not just status codes. No order dependence and no over-mocking: real Wagtail views and API are exercised. Migration checks use the real loader and makemigrations. Matches the existing Django test style.

## Gaps identified
- Informational: no POST test of the edit form (tick and publish) for end-to-end AC-2 through the admin.
- Informational: migration against pre-existing rows is not simulated, and reverse migration is not tested; AddField with default and the state check stand in.
- Informational: the unknown-field 400 is covered only by the runtime probe, not a unit test.
- Informational: the migration uses single quotes (nit, ruff passes).

## Implementation bugs
None found.

## Recommendation
Merge. There are no regressions, every acceptance criterion AC-1 to AC-6 has direct tests with meaningful assertions, the runtime check passed, and the full suite is green. The remaining gaps are informational only.
