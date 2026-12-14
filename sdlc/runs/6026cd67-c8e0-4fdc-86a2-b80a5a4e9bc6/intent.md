# Mark bread pages as gluten free

### Goal

Editors can mark a bread page as gluten free with a yes/no option that defaults to no. The value is editable in the page editor, returned by the content API, and shown as a "Gluten free" label on the bread detail page when it is set.

### Scope

- Add a `gluten_free` BooleanField (default False) to `BreadPage` in `bakerydemo/breads/models.py`.
- Add the database migration `bakerydemo/breads/migrations/0012_breadpage_gluten_free.py`, depending on `0011_alter_breadpage_body`.
- Add `FieldPanel("gluten_free")` to `BreadPage.content_panels`.
- Add `APIField("gluten_free")` to `BreadPage.api_fields`.
- In `bakerydemo/templates/breads/bread_page.html`, render a "Gluten free" label inside the `.bread-detail__meta` block only when `page.gluten_free` is true.
- Add tests under `bakerydemo/breads/tests/` covering the model, the editor form, the API and the page display.

### Constraints

- Do not edit the demo fixture or the load/reset commands. Existing breads and demo data must load and render unchanged; the migration default (False) fills existing rows.
- The migration must be additive only. Do not alter existing columns or the `body` StreamField.
- The API field is read-only, consistent with `origin` and `bread_type`.
- Reuse the existing `bread-detail__meta-title` and `bread-detail__meta-content` classes for the label; no new CSS.
- Repository state: indexed snapshot at commit c710d36815; the latest breads migration there is `0011_alter_breadpage_body.py`.

### Acceptance criteria

- AC-1: Given a new bread page is created in the editor and the gluten free option is left untouched, When it is saved, Then `gluten_free` is False.
- AC-2: Given an editor is on the bread page edit form, When they tick "Gluten free" and publish, Then the stored page has `gluten_free` set to True.
- AC-3: Given a live bread page with `gluten_free` True, When its detail page is requested, Then the metadata block shows a "Gluten free" label.
- AC-4: Given a live bread page with `gluten_free` False, When its detail page is requested, Then no "Gluten free" label is rendered.
- AC-5: Given a live bread page with `gluten_free` True, When the Pages API detail endpoint is requested, Then the JSON response includes `"gluten_free": true`.
- AC-6: Given bread pages that existed before the migration, When the migration is applied, Then their `gluten_free` value is False and the demo data loads without error.
- AC-7: Given the migration is applied, When `makemigrations --check` runs, Then no further model changes are detected.

### Non-goals

- No filtering of the bread listing by gluten free status.
- No gluten free badge on listing cards.
- No API write support for the field.
- No changes to the demo fixture or to `load_initial_data` / `reset_demo`.
- No ingredient-level allergen or dietary logic.
