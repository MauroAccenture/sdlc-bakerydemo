### Criterion traceability

| Criterion | Probe(s) | Test file(s) | Status |
|---|---|---|---|
| **AC-1** Given orders exist, When a staff user opens the orders listing in the admin, The | - | app/bakerydemo/cart/tests/test_order_admin.py | test-linked |
| **AC-2** Given an order, When staff search by its order number, Then only that order is r | - | app/bakerydemo/cart/tests/test_order_admin.py | test-linked |
| **AC-3** Given an order in status new, When staff change the status to preparing, Then th | - | app/bakerydemo/cart/tests/test_order_admin.py | test-linked |
| **AC-4** Given a user without order permissions, When they open the orders admin, Then ac | orders-admin-anonymous-denied | app/bakerydemo/cart/tests/test_order_admin.py | FAILED |
| **AC-5** Given an order, When staff open its detail view, Then billing, delivery, items,  | - | app/bakerydemo/cart/tests/test_order_admin.py | test-linked |

Test-linked criteria pass or fail with the suite: PASS
