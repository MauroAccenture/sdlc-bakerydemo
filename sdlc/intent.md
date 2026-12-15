# Place order, confirmation message and cart clearing

### Goal

Submitting checkout creates a persisted order, shows a confirmation to the visitor, and empties the cart.

### Scope

- Create an Order model (billing and delivery details, payment method and status, created timestamp, order number) and OrderItem model (bread name and unit price snapshot, quantity, line total).
- On successful submit: save the order, empty the session cart, show a confirmation page with the order number and a link back to the home page.
- Order model and migration live in a new app (for example bakerydemo/orders/).

### Constraints

- Prices are snapshotted on order items so later price changes do not alter past orders.
- Cart is emptied only after the order is saved successfully.
- A failed payment or validation error keeps the cart intact.

### Acceptance criteria

- AC-1: Given a valid checkout, When the visitor submits the order, Then an Order and its OrderItems are saved with the snapshotted unit prices and totals.
- AC-2: Given a successful order, When the confirmation page renders, Then it shows a confirmation message, the order number and a link to the home page.
- AC-3: Given a successful order, When the visitor opens the cart icon afterwards, Then the cart is empty and the count shows 0.
- AC-4: Given a payment failure or form error, When the visitor submits, Then no order is marked as completed and the cart still contains its items.
- AC-5: Given a bread price is changed in the admin after an order was placed, When the old order is viewed, Then its items keep the original price.

### Non-goals

- Order confirmation emails.
- Order editing or cancellation by the customer.
