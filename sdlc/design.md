# Technical design: Editor-managed gluten-free flag on bread pages

## 1. Overview
Add a boolean `gluten_free` field to `BreadPage`. Editors set it in the Wagtail page edit form, readers see a "Gluten free" label on the bread detail page when it is set, and API clients see `gluten_free` in the Wagtail pages API output. Existing pages default to `False`.

The target-branch `app/bakerydemo/breads/models.py` was read in this run. It has no `gluten_free` field. The latest migration is `0011_alter_breadpage_body.py`.

## 2. Architecture changes
None at system level. This is one model field, one migration, one panel, one API field and one template block, all in the existing breads app.

## 3. Files to create or modify
| File | Action | Purpose |
|---|---|---|
| bakerydemo/breads/models.py | MODIFY | `BreadPage` (read in full) has no gluten-free field. Add the field, a `FieldPanel` and an `APIField`. |
| bakerydemo/breads/migrations/0012_breadpage_gluten_free.py | CREATE | `AddField` migration depending on `0011_alter_breadpage_body` (the last migration listed). Generate it with `makemigrations`. |
| bakerydemo/templates/breads/bread_page.html | MODIFY | The meta box (read in full) has Origin, Type and Ingredients blocks only. Add a conditional gluten-free label. |
| bakerydemo/breads/test_gluten_free.py | CREATE | Tests for AC-1 to AC-6. Uses the `test*.py` discovery pattern. No existing breads test file was found by search, so this avoids clashing with a `tests.py` or `tests/` package. |

### 3b. Candidates to confirm
None. CSS changes are not needed because the existing `bread-detail__meta-*` classes are reused.

## 4. Implementation plan
1. In `BreadPage`, add this after `ingredients`:
   `gluten_free = models.BooleanField(default=False, help_text="Tick if this bread is gluten free.")`.
2. In `BreadPage.content_panels`, add `FieldPanel("gluten_free")` after `FieldPanel("bread_type")` and before the "Additional Metadata" `MultiFieldPanel`. It must not sit in the collapsed panel, so the checkbox is visible without expanding anything.
3. In `BreadPage.api_fields`, add `APIField("gluten_free")` after `APIField("ingredients")`.
4. Run `uv run python manage.py makemigrations breads -n breadpage_gluten_free`. Expect a single `AddField` with `BooleanField(default=False, help_text=...)`. Adding a field with a default backfills existing rows with False (AC-6). The `makemigrations --check` gate must pass.
5. In `bread_page.html`, inside `.bread-detail__meta`, after the Type block and before the ingredients `{% with %}`, add:
   ```
   {% if page.gluten_free %}
       <p class="bread-detail__meta-title">Dietary</p>
       <p class="bread-detail__meta-content">Gluten free</p>
   {% endif %}
   ```
   The markup is plain HTML with no JavaScript. The text is in the page, so it is accessible to screen readers.
6. Write the tests (section 8).

## 5. Data model changes
`breads_breadpage.gluten_free boolean NOT NULL DEFAULT false`. The Django migration is `AddField(model_name="breadpage", name="gluten_free", field=models.BooleanField(default=False, help_text="Tick if this bread is gluten free."))`. It is reversible.

## 6. API design
No new endpoint. The existing Wagtail pages API gains one field.

All client calls go to the default entrypoint (the Django/Wagtail server, http://127.0.0.1:8100). The routing already exists in the project URL configuration. I assumed the `/api/v2/pages/` prefix from the standard Wagtail setup and did not verify it. The Coder should confirm it with a text search for `WagtailAPIRouter` and fix the probe path if it differs.

- Detail: `GET /api/v2/pages/{id}/`, no auth, for a live page. Response excerpt: `{"id": 7, "meta": {"type": "breads.BreadPage"}, "title": "Rye", "gluten_free": true, ...}`.
- List: `GET /api/v2/pages/?type=breads.BreadPage&fields=gluten_free`. Response excerpt: `{"meta": {"total_count": 1}, "items": [{"id": 7, "title": "Rye", "gluten_free": false}]}`.

## 7. Error handling
No new error paths. A missing or unpublished page returns the standard Wagtail 404 `{"message": "not found"}`. An unknown `fields` value in the list API returns the standard Wagtail 400 `{"message": "unknown fields: ..."}`. The checkbox cannot fail validation, because an unticked box means False.

## 8. Testing strategy
In `bakerydemo/breads/test_gluten_free.py`, use `wagtail.test.utils.WagtailPageTestCase` or `TestCase`. Build a `BreadsIndexPage` under the site root and `BreadPage` children.
- AC-1: log in as a superuser and GET the edit view. Assert the form field `gluten_free` exists, is a checkbox, and its initial value is False. Also assert `BreadPage._meta.get_field("gluten_free").default is False`.
- AC-2: create a live page with `gluten_free=True`. GET its URL and assert it contains "Gluten free".
- AC-3: create a live page with `gluten_free=False`. Assert the response does not contain "Gluten free".
- AC-4: GET `/api/v2/pages/{id}/` for the True page. Assert JSON `gluten_free is True`.
- AC-5: same for the False page. Assert `gluten_free is False`.
- AC-6: create a page without passing `gluten_free`. Assert it is False and the detail view returns 200. Also run `makemigrations --check`.

## 9. Environment variables
None.

## 10. Risks and mitigations
- Risk: the migration number conflicts with another branch. Mitigation: the Coder confirms the latest migration on the branch before generating it. `0011` is the last one seen.
- Risk: the API path prefix is assumed. Mitigation: see section 6, and the probe fails fast if it is wrong.
- Risk: existing revisions in the database lack `gluten_free`. Mitigation: the model default applies when a revision is loaded.

## 11. Guidelines consulted
None found. Queries run: "UX look and feel labels badges", "API field naming, migrations, testing, accessibility", "editor admin field guidelines". All returned no results. `recall` also found no prior decisions.

## 11. Out of scope
Filtering or searching by gluten-free, badges on listing cards, other dietary fields, and anything to do with the rolled-back stories on the board.
