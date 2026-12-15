### Criterion traceability

| Criterion | Probe(s) | Test file(s) | Status |
|---|---|---|---|
| **AC-1** Given a valid checkout form with PayPal selected, When the visitor submits, Then | - | app/bakerydemo/cart/tests/test_checkout_payment.py, app/bakerydemo/payments/tests/test_payments.py | test-linked |
| **AC-2** Given the mock provider runs, When it returns, Then the order payment status is  | - | app/bakerydemo/cart/tests/test_checkout_payment.py | test-linked |
| **AC-3** Given the payment provider interface, When a second provider class is registered | - | app/bakerydemo/cart/tests/test_checkout_payment.py, app/bakerydemo/payments/tests/test_payments.py | test-linked |
| **AC-4** Given the mock is used, When the admin views the order, Then the payment method  | - | app/bakerydemo/cart/tests/test_checkout_payment.py | test-linked |

Test-linked criteria pass or fail with the suite: PASS
