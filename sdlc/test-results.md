# Test results

## Summary
Passed: 25 | Failed: 0 | Skipped: 0 | Duration: 3.6s

(Full suite, official command `env DJANGO_SETTINGS_MODULE=bakerydemo.settings.test uv run python manage.py test` from `app/`: Ran 25 tests, OK. 11 existing + 14 new. The breads-only run executed 14 tests in 1.8s, OK.)

Build and lint gate (all via `uv run`, from `app/`): `ruff check .` passed, `ruff format --check .` passed (47 files), `manage.py check` found no issues, `makemigrations --check --noinput` reported no changes.

Runtime check: sdlc/runtime-check.md exists with verdict PASSED (migrate, load_initial_data, web start, API list probe with `fields=gluten_free` returned 200, unknown-field probe returned 400).

## Test cases
All in `bakerydemo/breads/test_gluten_free.py`, all New, all executed and passed.

| Test | Status | New/Updated/Existing | Description |
|---|---|---|---|
| test_ac1_model_field_defaults_to_false | PASS | New | AC-1: model field default is False |
| test_ac1_edit_form_has_unchecked_checkbox | PASS | New | AC-1: edit form has a `gluten_free` BooleanField with CheckboxInput, unchecked for a non-gluten-free page |
| test_ac1_edit_form_checkbox_checked_when_page_is_gluten_free | PASS | New | AC-1: edit form checkbox is checked when the page is gluten free |
| test_ac1_add_form_checkbox_unchecked_by_default | PASS | New | AC-1: add-page form checkbox is unchecked by default |
| test_ac2_detail_page_shows_label_when_gluten_free | PASS | New | AC-2: detail page returns 200 and contains "Gluten free" |
| test_ac3_detail_page_hides_label_when_not_gluten_free | PASS | New | AC-3: detail page returns 200 and has no "Gluten free" |
| test_ac4_api_detail_returns_true | PASS | New | AC-4: `/api/v2/pages/{id}/` returns `gluten_free` true |
| test_ac5_api_detail_returns_false | PASS | New | AC-5: `/api/v2/pages/{id}/` returns `gluten_free` false |
| test_api_list_includes_gluten_free_field | PASS | New | List API with `fields=gluten_free` returns true/false per page |
| test_api_unpublished_page_returns_404 | PASS | New | Unpublished page returns 404 from the API |
| test_ac6_page_created_without_value_is_false_and_renders | PASS | New | AC-6: page created without a value is False, renders 200, no label |
| test_ac6_no_pending_model_changes | PASS | New | AC-6: `makemigrations --check --dry-run` finds no pending changes |
| test_ac6_migration_0012_depends_on_0011 | PASS | New | AC-6: migration 0012 depends on 0011 |
| test_origin_type_ingredients_and_label_render_together | PASS | New | Origin, Type, Ingredients (and their values) and the label all render on the bread page |

## Regression report
| Existing test | Result | Classification | Notes |
|---|---|---|---|
| bakerydemo.base.tests.test_home_page (HomePageRenderTest) | PASS | PASSING | untouched |
| bakerydemo.base.tests.test_seo (RobotsTxtTest, SeoMetadataRenderTest) | PASS | PASSING | untouched |
| bakerydemo.base.tests.test_sitemap (SitemapCacheTest) | PASS | PASSING | untouched |
| bakerydemo.blog.tests (BlogPageTests) | PASS | PASSING | untouched |

The baseline (sdlc/test-baseline.txt) lists 11 tests, all OK, so there are no pre-existing failures.

## Coverage areas
Covered: AC-1 to AC-6 (model default, edit and add form checkbox, label shown and hidden on the detail page, API detail and list for true and false, default for pages created without a value, migration consistency and dependency). Also covered: rendering of Origin, Type and Ingredients next to the label, and the 404 for an unpublished page in the API.

Not covered:
- Migration execution against pre-existing rows is not simulated. The AddField with default False and the migration-state check stand in for it.
- Posting the edit form to save the value is not tested.
- The 400 for an unknown `fields` value is covered only by the runtime-check probe, not by a unit test.

## Implementation bugs found
None

## Non-blocking observations
- [note] A POST test of the edit form (tick the box and publish) would give end-to-end coverage of AC-2 through the admin.
- [note] The migration file uses single quotes (Django's generated style), while the ruff format check passes. No action needed.
