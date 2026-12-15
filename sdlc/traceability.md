### Criterion traceability

| Criterion | Probe(s) | Test file(s) | Status |
|---|---|---|---|
| **AC-1** Given a valid checkout, When the visitor submits the order, Then an Order and it | - | app/bakerydemo/cart/tests/test_checkout.py, app/bakerydemo/cart/tests/test_checkout_payment.py, app/bakerydemo/cart/tests/test_order_placement.py | test-linked |
| **AC-2** Given a successful order, When the confirmation page renders, Then it shows a co | confirmation-without-order-redirects | app/bakerydemo/cart/tests/test_checkout.py, app/bakerydemo/cart/tests/test_checkout_payment.py, app/bakerydemo/cart/tests/test_order_placement.py | verified |
| **AC-3** Given a successful order, When the visitor opens the cart icon afterwards, Then  | - | app/bakerydemo/cart/tests/test_checkout.py, app/bakerydemo/cart/tests/test_checkout_payment.py, app/bakerydemo/cart/tests/test_order_placement.py | test-linked |
| **AC-4** Given a payment failure or form error, When the visitor submits, Then no order i | checkout-post-empty-cart-no-order | app/bakerydemo/cart/tests/test_checkout.py, app/bakerydemo/cart/tests/test_checkout_payment.py, app/bakerydemo/cart/tests/test_order_placement.py | verified |
| **AC-5** Given a bread price is changed in the admin after an order was placed, When the  | - | app/bakerydemo/cart/tests/test_checkout.py, app/bakerydemo/cart/tests/test_order_placement.py | test-linked |

Test-linked criteria pass or fail with the suite: PASS
