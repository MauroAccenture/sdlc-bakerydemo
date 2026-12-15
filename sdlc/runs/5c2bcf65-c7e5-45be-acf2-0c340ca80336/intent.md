# Session-based shopping cart with add-to-cart buttons and header cart icon

### Goal

Visitors can add breads to a cart without logging in; the cart lives in the server session and is not stored in the database.

### Scope

- Add an "Add to cart" button on the bread individual page and on each card of the bread listing page.
- Store the cart in the Django session (item = bread page id, quantity, unit price snapshot).
- Add a cart icon at the top right of the header showing the total item count; it links to the cart page.
- Cart page lists items with quantity, line total and grand total, with controls to change quantity and remove items, and a button to proceed to checkout.

### Constraints

- No database model for the cart; no login required.
- Uses the existing session middleware; must work for anonymous visitors.
- Code references: bakerydemo/templates/includes/header.html, bakerydemo/templates/breads/bread_page.html, bakerydemo/templates/breads/breads_index_page.html.

### Acceptance criteria

- AC-1: Given an anonymous visitor on a bread page, When they click Add to cart, Then the cart icon count increases by one and the item appears in the cart.
- AC-2: Given a bread already in the cart, When the visitor clicks Add to cart on the listing page, Then its quantity increases by one and no duplicate line is created.
- AC-3: Given items in the cart, When the visitor changes a quantity to 0 or clicks remove, Then the item is removed and totals are recalculated.
- AC-4: Given a visitor closes and reopens the browser within the session lifetime, When they open the cart, Then the items are still there.
- AC-5: Given an empty cart, When the visitor opens the cart page, Then an empty-state message is shown with a link back to the breads listing.

### Non-goals

- Persisting carts to the database or syncing across devices.
- Wishlists or saved-for-later items.
- Stock or inventory checks.
