# Add gluten-free flag to bread pages for editors, readers and API clients

### Goal

Editors can mark a bread page as gluten free in the Wagtail admin. Readers see the flag on the bread detail page, and API clients receive it in the bread page API response.

### Scope

- Add a boolean `gluten_free` field (default False) to `BreadPage` in `bakerydemo/breads/models.py`.
- Add a `FieldPanel("gluten_free")` to the bread page edit panels so editors can set it.
- Add `APIField("gluten_free")` to `BreadPage.api_fields` so the pages API returns it.
- Show the gluten-free value on the bread detail template so readers can see it.
- Add the Django migration for the new field.

### Constraints

- Snapshot reference: indexed at commit e791a338e0 (2026-12-16); `gluten_free` does not appear in that snapshot, so the work starts from the current code.
- Existing bread records must load with gluten_free = False after the migration; no other data is changed.
- Follow the existing `BreadPage` panel and api_fields patterns.

### Acceptance criteria

- AC-1: Given an editor opens a bread page in the Wagtail admin, When they view the content panels, Then a gluten-free checkbox is shown and can be saved.
- AC-2: Given a bread page is saved with gluten free checked, When a reader opens its detail page, Then the page shows that the bread is gluten free.
- AC-3: Given a bread page is saved with gluten free unchecked, When a reader opens its detail page, Then the page does not show the gluten-free indication.
- AC-4: Given a bread page with gluten free set, When an API client requests the bread page via the pages API, Then the response includes `gluten_free` with the boolean value.
- AC-5: Given bread pages that existed before the migration, When the migration runs, Then they have gluten_free = false and no other field changes.

### Non-goals

- No filtering or search by gluten-free status.
- No changes to ingredients or the bread_type model.
- No gluten-free badge on listing pages or the homepage.
