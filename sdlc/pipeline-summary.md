## 🤖 AI-generated feature: Mark bread pages as gluten free

### Design
I designed the "Gluten free" flag for bread pages and wrote sdlc/design.md, sdlc/deliverables.json and sdlc/probes.json. The tool results confirmed all three writes, but nothing has been built or run yet.

### Implementation
Build summary

### Code review
❌ - manage.py must run through `uv run ./manage.py`.

### Tests
A = 0

### QA
❌ Do not merge yet. R is CLEAN, F is 0 and E is above 80%, and the tests are of go

### Cost
Model spend for this run: $4.0344 of $5.00 budget (ModelGateway ledger).

---
See `sdlc/` for full agent reports.

### Criterion traceability

| Criterion | Probe(s) | Test file(s) | Status |
|---|---|---|---|
| **AC-1** Given a new bread page is created in the editor and the gluten free option is le | - | - | UNCOVERED |
| **AC-2** Given an editor is on the bread page edit form, When they tick "Gluten free" and | - | - | UNCOVERED |
| **AC-3** Given a live bread page with `gluten_free` True, When its detail page is request | - | - | UNCOVERED |
| **AC-4** Given a live bread page with `gluten_free` False, When its detail page is reques | - | - | UNCOVERED |
| **AC-5** Given a live bread page with `gluten_free` True, When the Pages API detail endpo | pages-api-bread-gluten-free-field, pages-api-unknown-field-rejected | - | UNCOVERED |
| **AC-6** Given bread pages that existed before the migration, When the migration is appli | - | - | UNCOVERED |
| **AC-7** Given the migration is applied, When `makemigrations --check` runs, Then no furt | - | - | UNCOVERED |

⚠️ Not covered by any probe or test: AC-1, AC-2, AC-3, AC-4, AC-5, AC-6, AC-7.

Test-linked criteria pass or fail with the suite: PASS


## ⚠️ Needs human review

The pipeline did not resolve the following findings. Do not merge without review.

- **code_review** (rejected): Code review not APPROVED after all retries (sdlc/code-review.md)
- **qa** (rejected): QA review not APPROVED after all retries (sdlc/qa-review.md)
- **coder** (validation_gate_failed): uv run ruff check . exit 2; uv run ruff format --check . exit 2; uv run ./manage.py check exit 1; uv run ./manage.py makemigrations --check --noinput exit 1
- **coder** (validation_gate_failed): uv run ruff check . exit 2; uv run ruff format --check . exit 2; uv run ./manage.py check exit 1; uv run ./manage.py makemigrations --check --noinput exit 1
- **code_reviewer** (loop_exhausted): coder_loop exhausted after 2 attempts (code_reviewer still 'rejected'); continuing to 'approved' with the finding recorded
- **qa** (loop_exhausted): qa_loop exhausted after 2 attempts (qa still 'rejected'); continuing to 'approved' with the finding recorded
- **traceability** (criteria_uncovered): not covered by any probe or test: AC-1, AC-2, AC-3, AC-4, AC-5, AC-6, AC-7
