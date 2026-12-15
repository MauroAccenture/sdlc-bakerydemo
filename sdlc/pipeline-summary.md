## 🤖 AI-generated feature: Place order, confirmation message and cart clearing

### Design
I designed the order placement feature and wrote sdlc/design.md, sdlc/deliverables.json and sdlc/probes.json. The design adds an OrderItem snapshot model to the existing cart app instead of creating a new orders app. Checkout now creates the Order and its items in one transaction. The cart is emptie

### Implementation
Build summary

### Code review
✅ approved

### Tests
The new test file and the report are written, and the full suite passes.

### QA
✅ approved

### Cost
Model spend for this run: $3.5103 of $7.00 budget (ModelGateway ledger).

---
See `sdlc/` for full agent reports.

### Criterion traceability

| Criterion | Probe(s) | Test file(s) | Status |
|---|---|---|---|
| **AC-1** Given a valid checkout, When the visitor submits the order, Then an Order and it | - | app/bakerydemo/cart/tests/test_checkout.py, app/bakerydemo/cart/tests/test_checkout_payment.py, app/bakerydemo/cart/tests/test_order_placement.py | test-linked |
| **AC-2** Given a successful order, When the confirmation page renders, Then it shows a co | confirmation-without-order-redirects | app/bakerydemo/cart/tests/test_checkout.py, app/bakerydemo/cart/tests/test_checkout_payment.py, app/bakerydemo/cart/tests/test_order_placement.py | verified |
| **AC-3** Given a successful order, When the visitor opens the cart icon afterwards, Then  | - | app/bakerydemo/cart/tests/test_checkout.py, app/bakerydemo/cart/tests/test_checkout_payment.py, app/bakerydemo/cart/tests/test_order_placement.py | test-linked |
| **AC-4** Given a payment failure or form error, When the visitor submits, Then no order i | checkout-post-empty-cart-no-order | app/bakerydemo/cart/tests/test_checkout.py, app/bakerydemo/cart/tests/test_checkout_payment.py, app/bakerydemo/cart/tests/test_order_placement.py | verified |
| **AC-5** Given a bread price is changed in the admin after an order was placed, When the  | - | app/bakerydemo/cart/tests/test_checkout.py, app/bakerydemo/cart/tests/test_order_placement.py | test-linked |

Test-linked criteria pass or fail with the suite: PASS
