# Add prices to bread products

### Goal

Each bread page has a price so that visitors can see what a product costs and the cart can compute totals.

### Scope

- Add a price field (decimal, currency EUR, non-negative) to BreadPage, editable in the Wagtail admin.
- Add a Django migration that sets a reasonably random price for every existing bread page so the demo has prices out of the box; the admin can change them later.
- Show the price on the bread individual page and on the bread listing cards.

### Constraints

- Prices are stored as decimals, never floats.
- The migration must be idempotent and reversible, and must not overwrite a price already set by an admin.
- Code references: bakerydemo/breads/models.py (BreadPage), bakerydemo/breads/migrations/ (latest 0012_breadpage_gluten_free.py), bakerydemo/templates/breads/bread_page.html, bakerydemo/templates/breads/breads_index_page.html. Indexed snapshot f0c92774a3 has no price code.

### Acceptance criteria

- AC-1: Given a bread page in the admin, When an editor enters a price of 4.50 and publishes, Then the price is stored and shown on the bread page.
- AC-2: Given a database with existing bread pages, When the migration runs, Then every bread page without a price gets a random price between 2.00 and 15.00 with two decimals.
- AC-3: Given an admin has changed a price, When the migration is re-run or reversed, Then the admin-set price is not overwritten.
- AC-4: Given a negative price is entered in the admin, When the page is saved, Then validation rejects it with an error message.
- AC-5: Given the breads listing page, When it renders, Then each bread card shows its price.

### Non-goals

- Currency conversion, tax calculation, discounts or promotions.
- Variants or sizes with different prices.
