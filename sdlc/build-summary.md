# Build summary

## Summary
Extended the `cart.Order` model with `order_number` (`BK-` plus the zero-padded pk), a fulfilment `status` (new/paid/preparing/delivered/cancelled) and `status_changed_at`. `save()` stamps the change time on creation and on every status change. The model also has display properties for the billing, delivery and items JSON fields. Migration 0002 adds the fields and backfills existing rows. `OrderViewSet` now has search by order number and billing email, a status filter and a created-date range filter. It also has new list columns, a richer inspect view and a `status` edit panel. Add and delete views are disabled. The checkout view sets the initial status.

## Files changed
| File | Action | Description |
|---|---|---|
| app/bakerydemo/cart/models.py | modify | New fields, `STATUS_CHOICES`, status-change stamping in `save()`, order number assignment, `__str__`, display properties |
| app/bakerydemo/cart/migrations/0002_order_status_order_number.py | create | AddField x3 and RunPython backfill |
| app/bakerydemo/cart/wagtail_hooks.py | modify | `OrderFilterSet`, `search_fields`, `filterset_class`, `list_display`, `inspect_view_fields`, `status` panel, add/delete views disabled |
| app/bakerydemo/cart/views.py | modify | `status="paid" if result.status == "paid" else "new"` on checkout order creation |

## Files not changed
None. The test file `cart/tests/test_order_admin.py` belongs to the Tester agent and was not written.

## Unplanned file changes
None.

## New dependencies added
None.

## New environment variables required
None.

## Assumptions made
- The date range filter uses Wagtail's `DateRangePickerWidget`. The default django_filters widget raised `TemplateDoesNotExist: django_filters/widgets/multiwidget.html`.
- `add_view_enabled` and `delete_view_enabled` are supported by this Wagtail version. `manage.py check` passes with both set to `False`.
- No company guidelines were found (`search_restricted` returned no results).
- Verification: `ruff check`, `ruff format --check`, `manage.py check` and `makemigrations --check` are clean. `manage.py test bakerydemo.cart` ran 84 tests and passed (1 expected failure, which was already there).
