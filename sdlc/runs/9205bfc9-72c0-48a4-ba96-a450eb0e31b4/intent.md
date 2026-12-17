# Add editor-managed gluten-free flag to bread pages for readers and API clients

### Goal

Editors can mark a bread page as gluten free in the Wagtail admin. Readers see the flag on the bread detail page, and API clients see it in the bread page API output.

### Scope

- Add a boolean gluten-free field to the bread page model, editable in the page edit form, default unchecked, with a migration.
- Show a gluten-free label on the bread detail page template when the flag is set.
- Include the gluten-free value in the bread page's Wagtail API representation.

### Constraints

- The indexed snapshot (e791a338e0, 2026-12-16) has no gluten-free field in the bread model or templates. The implementer must confirm the current bread model on the target branch before changing it.
- Use existing Django and Wagtail patterns. Templates stay plain HTML and CSS, with no new JavaScript.
- Existing bread pages must keep working after the migration, with the flag defaulting to unchecked.

### Acceptance criteria

- AC-1: Given an editor opens a bread page in the Wagtail admin, When they view the page edit form, Then a gluten-free checkbox is present and unchecked by default.
- AC-2: Given an editor ticks gluten free and publishes a bread page, When a reader opens its detail page, Then the page shows a gluten-free label.
- AC-3: Given a bread page is not marked gluten free, When a reader opens its detail page, Then no gluten-free label is shown.
- AC-4: Given a published bread page marked gluten free, When an API client requests that page from the pages API, Then the response includes gluten_free set to true.
- AC-5: Given a published bread page not marked gluten free, When an API client requests that page from the pages API, Then the response includes gluten_free set to false.
- AC-6: Given bread pages that existed before this change, When the migration runs, Then they load without error and report gluten_free as false.

### Non-goals

- Filtering or searching breads by gluten-free status.
- Gluten-free badges on listing cards.
- Other dietary fields.
- Restoring, reconciling or deleting the rolled-back stories on the board.
