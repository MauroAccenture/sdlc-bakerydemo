# Order management in the Wagtail admin

### Goal

Staff can review, search and update the status of customer orders from the Wagtail admin.

### Scope

- Register Order as a Wagtail snippet or ModelAdmin-style viewset with list view, search by order number and billing email, and filter by status and created date.
- Order detail view showing billing and delivery details, items, totals, payment method and payment reference.
- Staff can change order status through a defined set: new, paid, preparing, delivered, cancelled.

### Constraints

- Only users with admin or order permissions can access the order views.
- Status changes are recorded with the time of change.
- Code references: follow the pattern in bakerydemo/breads/wagtail_hooks.py (SnippetViewSet with filterset_class).

### Acceptance criteria

- AC-1: Given orders exist, When a staff user opens the orders listing in the admin, Then orders are listed with order number, date, total and status.
- AC-2: Given an order, When staff search by its order number, Then only that order is returned.
- AC-3: Given an order in status new, When staff change the status to preparing, Then the new status is saved and the change time is recorded.
- AC-4: Given a user without order permissions, When they open the orders admin, Then access is denied.
- AC-5: Given an order, When staff open its detail view, Then billing, delivery, items, totals and payment reference are displayed.

### Non-goals

- Customer-facing order history or login.
- Shipping label or invoice generation.
