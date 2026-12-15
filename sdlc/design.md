# Technical design: Order management in the Wagtail admin

## 1. Overview
Staff review, search and update the status of customer orders in the Wagtail admin. An `OrderViewSet` (a `ModelViewSet`, registered through `register_admin_viewset` under the name `orders`) already exists in `bakerydemo/cart/wagtail_hooks.py`. It has a list, an inspect view and an edit panel for `payment_status` only. The `Order` model has none of these:
- an order number,
- a fulfilment status (new, paid, preparing, delivered, cancelled),
- a status-change timestamp.

This design extends the model and the viewset. It adds search by order number and billing email, filters on status and created date, a readable detail view and editing of the fulfilment status. Each status change is timestamped.

Assumptions (the intent is not specific on these):
- "Order number" is a new stored field, `BK-` plus the zero-padded pk (e.g. `BK-000042`). The model has no such field and the id alone is not searchable as text.
- The fulfilment `status` is separate from the existing `payment_status` (a payment outcome). `payment_status` stays and is not editable in the admin.
- "Time of change" is recorded as `status_changed_at`, the time of the last status change. A full history table is out of scope.
- The intent names a SnippetViewSet pattern, but the existing Order admin is a `ModelViewSet` with URL namespace `orders`, and tests rely on `orders:index` and `orders:inspect`. The design keeps the existing `ModelViewSet` and follows the `search_fields` / `filterset_class` pattern from `breads/wagtail_hooks.py`.

## 2. Architecture changes
- Model `cart.Order` gains `order_number`, `status` and `status_changed_at`.
- It also gains display properties for the JSON fields, and `save()` logic that stamps the status change.
- New migration `0002`: add the fields and backfill existing rows.
- `OrderViewSet` gets `search_fields`, `filterset_class`, a new `list_display`, a richer `inspect_view_fields` and the `status` panel.
- Checkout view sets `status` on creation.
- Access control uses Wagtail's standard model permission policy of the `ModelViewSet`. Superusers and users with `cart.view_order` and `cart.change_order`, plus `wagtailadmin.access_admin`, get access. No new permission code is needed.

## 3. Files to create or modify
| File | Action | Purpose |
|---|---|---|
| bakerydemo/cart/models.py | MODIFY | Order has no order_number, status or status_changed_at (file read); add them, plus display properties and save() stamping |
| bakerydemo/cart/migrations/0002_order_status_order_number.py | CREATE | Schema changes and RunPython backfill (migration 0001 read; only payment_status exists) |
| bakerydemo/cart/wagtail_hooks.py | MODIFY | OrderViewSet (file read) lacks search, filters, status panel and the needed columns |
| bakerydemo/cart/views.py | MODIFY | checkout_view calls `Order.objects.create(...)` (file read); set `status` to `"paid"` there |
| bakerydemo/cart/tests/test_order_admin.py | CREATE | Tests for AC-1 to AC-5 (Tester) |

### 3b. Candidates to confirm
None. `cart/tests/test_checkout_payment.py::OrderAdminTest` (seen in search) must keep passing: it needs the list to show "PayPal (mock)" and `payment_reference`, and the inspect view to show "PayPal (mock)". Both stay in the design.

## 4. Implementation plan
1. **models.py**
   - Add `STATUS_CHOICES = [("new","New"),("paid","Paid"),("preparing","Preparing"),("delivered","Delivered"),("cancelled","Cancelled")]`.
   - Add the fields:
     - `order_number = models.CharField(max_length=20, unique=True, null=True, blank=True, editable=False)`
     - `status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="new")`
     - `status_changed_at = models.DateTimeField(null=True, blank=True, editable=False)`
   - Add `__init__(self, *a, **kw)`: call super, then `self._original_status = self.status`.
   - Add `save(self, *a, **kw)`:
     - `adding = self._state.adding`.
     - If `adding` or `self.status != self._original_status`: set `self.status_changed_at = timezone.now()`. If `update_fields` is passed, add `"status_changed_at"` to it.
     - Call `super().save(...)`.
     - If `not self.order_number`: set `self.order_number = f"BK-{self.pk:06d}"` and persist it with `type(self).objects.filter(pk=self.pk).update(order_number=self.order_number)`.
     - Set `self._original_status = self.status`.
   - Update `__str__` to `self.order_number or f"Order #{self.pk}"`.
   - Add properties returning `SafeString` via `format_html_join`:
     - `billing_display`: one "label: value" line per key of `self.billing`. Label = key without the `billing_`/`delivery_` prefix, underscores replaced by spaces and capitalised.
     - `delivery_display`: the same for `self.delivery`.
     - `items_display`: one line per entry of `self.lines`, as `"{quantity} x {title} @ {unit_price} = {line_total}"`.
     - Values are escaped by `format_html`. Tolerate missing keys and non-dict values (fall back to `str()`).
2. **Migration 0002**
   - `AddField` for `order_number` (null, unique), `status` (default "new") and `status_changed_at`.
   - `RunPython(backfill, noop)`:
     - set `order_number = f"BK-{pk:06d}"` for every row;
     - set `status = "paid"` where `payment_status == "paid"`, else `"new"`;
     - set `status_changed_at = created_at`.
   - Run `makemigrations` so the file matches the models exactly (the gate runs `makemigrations --check`). Ruff-format it.
3. **wagtail_hooks.py**
   - Add `OrderFilterSet(WagtailFilterSet)` with:
     - `status = ChoiceFilter(choices=Order.STATUS_CHOICES)`
     - `created_at = DateFromToRangeFilter(label="Created date")`, with a date range widget (`wagtail.admin.widgets.DateRangePickerWidget`-style, or `django_filters.widgets.DateRangeWidget`)
     - `Meta: model = Order; fields = []`.
   - On `OrderViewSet` set:
     - `search_fields = ("order_number", "billing_email")`
     - `filterset_class = OrderFilterSet`
     - `list_display = ("order_number", "created_at", "total", "status", "billing_email", "payment_method_label", "payment_reference")`
     - `inspect_view_fields = ("order_number", "created_at", "status", "status_changed_at", "billing_email", "billing_display", "delivery_display", "items_display", "total", "currency", "payment_provider", "payment_method_label", "payment_status", "payment_reference")`
     - `panels = [FieldPanel("status")]`
   - Keep `ordering = "-created_at"`, `inspect_view_enabled = True`, the icon and the registration hook.
   - If this Wagtail version supports `add_view_enabled` / `delete_view_enabled` on `ModelViewSet`, set both to `False`: orders come from checkout, not from staff. If the attributes are unsupported, skip this (verify with `manage.py check`).
4. **views.py**: in the `Order.objects.create(...)` call add `status="paid" if result.status == "paid" else "new"`.
5. Run ruff check, ruff format, `manage.py check` and `makemigrations --check`.

## 5. Data model changes
```
cart_order
  + order_number      varchar(20) NULL UNIQUE   -- "BK-000042", set after first save
  + status            varchar(20) NOT NULL DEFAULT 'new'
  + status_changed_at timestamptz NULL
```
The backfill is described in step 2 of section 4. `payment_status` is unchanged.

## 6. API design
There is no REST API. The admin pages come from the existing viewset, namespace `orders`, mounted under the Wagtail admin URL prefix. Every call is a browser request to the single Django server (default entrypoint). The routing is configured by the `register_admin_viewset` hook in `cart/wagtail_hooks.py` and Wagtail's admin `urls.py`; no new routing is needed.

| Method / path | Purpose | Auth |
|---|---|---|
| GET `/admin/orders/` | List. Supports `?q=BK-000042`, `?status=new`, `?created_at_after=...&created_at_before=...` | admin login plus view permission |
| GET `/admin/orders/inspect/<pk>/` | Detail | same |
| GET/POST `/admin/orders/edit/<pk>/` | Change status | change permission |

Example:
- Request: `GET /admin/orders/?q=BK-000042`.
- Response: 200 HTML. It has one table row with the order number, date, total, status, email, payment method and reference.
- Exact URLs are resolved with `reverse("orders:index")` and similar. Probes use `/admin/orders/`.

Status edit example: `POST /admin/orders/edit/42/` with `status=preparing` returns 302 to the list with a success message. The row now has `status="preparing"` and `status_changed_at` set to the current time.

## 7. Error handling
| Case | Result |
|---|---|
| Anonymous user | 302 to the admin login page |
| Logged-in user without admin access or without order permission | Wagtail permission-denied response (redirect to the admin home with the "Sorry, you do not have permission to access this area." message, or 403). No order data is shown. |
| Invalid status value on POST | 200, the edit form re-rendered with the field error "Select a valid choice..." |
| Unknown order pk | 404 |
| Search with no match | 200, empty list message |

## 8. Testing strategy
`cart/tests/test_order_admin.py` (Tester). It creates orders with `Order.objects.create`, a superuser, and a user with only `access_admin`.
- AC-1: the list as superuser contains the order number, the date, the total and the status. The status is shown as "New".
- AC-2: with two orders, `?q=<order_number>` shows only that one. Also search by billing email.
- Filters: `?status=paid` and a created-date range narrow the list.
- AC-3: POST the edit view with `status=preparing`. After `refresh_from_db`, `status == "preparing"` and `status_changed_at` is later than before. A save without a status change leaves `status_changed_at` unchanged.
- AC-4: a user with `access_admin` but no order permission gets 302 or 403 for `orders:index` and `orders:inspect`, with no order data in the response. Anonymous users get 302 to login. A user granted `cart.view_order` gets 200.
- AC-5: the inspect page contains the billing and delivery values, the item title and quantity, the total and the payment reference.
- Model: the `order_number` format after create.
- Regression: `OrderAdminTest` and the checkout tests still pass. The checkout creates a `status == "paid"` order.

## 9. Environment variables
None.

## 10. Risks and mitigations
- Backfill on large tables: it is a single pass of per-row updates, and the order count is small in this demo.
- `order_number` is set in a second query, so there is a brief window with `NULL`. It is nullable and unique, so concurrent creates do not conflict.
- JSON field shapes are not guaranteed. The display properties tolerate missing keys and non-dict values, falling back to `str()`.
- `ModelViewSet` filter or `add_view_enabled` APIs may differ between Wagtail versions. The Coder verifies with `manage.py check` and the tests.
- The billing email is personal data. Access is restricted to permitted staff, and the email is not exposed outside the admin.

## 11. Guidelines consulted
None found. Queries run: "admin permissions and access control for orders", "personal data billing email privacy PII", "testing guidelines and admin UI wording", "security access permissions". They returned no results.

## 11. Out of scope
- Customer-facing order history or login.
- Shipping label or invoice generation.
- A full status-history table or audit log.
- Editing order contents (billing, items, totals).
- Creating or deleting orders from the admin.
