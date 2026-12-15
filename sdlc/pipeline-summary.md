## 🤖 AI-generated feature: Add prices to bread products

### Design
I designed an optional, non-negative EUR `price` DecimalField on BreadPage, with a schema migration and a separate idempotent data migration that only sets prices where the price is NULL. The price shows on the bread page and, through a `show_price` flag, on the breads listing cards.

### Implementation
Build summary

### Code review
✅ approved

### Tests
A = 0

### QA
✅ approved

### Cost
Model spend for this run: $3.3912 of $5.00 budget (ModelGateway ledger).

---
See `sdlc/` for full agent reports.

### Criterion traceability

| Criterion | Probe(s) | Test file(s) | Status |
|---|---|---|---|
| **AC-1** Given a bread page in the admin, When an editor enters a price of 4.50 and publi | - | - | UNCOVERED |
| **AC-2** Given a database with existing bread pages, When the migration runs, Then every  | - | - | UNCOVERED |
| **AC-3** Given an admin has changed a price, When the migration is re-run or reversed, Th | - | - | UNCOVERED |
| **AC-4** Given a negative price is entered in the admin, When the page is saved, Then val | - | - | UNCOVERED |
| **AC-5** Given the breads listing page, When it renders, Then each bread card shows its p | breads-listing-renders | - | verified |

⚠️ Not covered by any probe or test: AC-1, AC-2, AC-3, AC-4.

Test-linked criteria pass or fail with the suite: PASS


## ⚠️ Needs human review

The pipeline did not resolve the following findings. Do not merge without review.

- **pii_scan** (pii_in_generated_code): app/bakerydemo/base/fixtures/bakerydemo.json contains what looks like card data
- **traceability** (criteria_uncovered): not covered by any probe or test: AC-1, AC-2, AC-3, AC-4
