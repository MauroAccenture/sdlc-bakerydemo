# Code review

## Verdict
REJECTED

## Summary
The implementation matches the design: model fields, save() stamping, backfill migration, filterset, search, list/inspect fields, status panel and the checkout status. All four deliverables exist and are non-empty. However, sdlc/runtime-check.md is FAILED (probe `orders-admin-anonymous-denied`: GET /admin/orders/ -> HTTP 200, expected 302). The runtime check is ground truth, and the Coder reports that no code changed this pass and that the failure is not fixed. The service log shows the server did answer 302 to /admin/login/?next=/admin/orders/, so the probe most likely followed the redirect and received the login page (200). That points to the probe configuration, not the app. It is still an unresolved FAILED result, so the change cannot be approved. build-summary.md was also not updated this pass.

## Findings
| Severity | File | Line / area | Issue | Suggested fix |
|---|---|---|---|---|
| critical | sdlc/runtime-check.md | probe orders-admin-anonymous-denied | Runtime check FAILED: GET /admin/orders/ -> HTTP 200, expected [302]. The log shows 302 followed by the login page, so the probe likely follows redirects. Still unresolved. | Re-run the runtime check with redirects disabled, or accept the final login page (200, 'Sign in - Wagtail') as the denial. Confirm the result is PASSED. |
| minor | app/bakerydemo/cart/models.py | save() | When `update_fields` is passed and order_number is unset, order_number is assigned only through a separate UPDATE. This is fine, but the stamped status_changed_at is added to update_fields only if the status changed. | None required. |
| minor | sdlc/build-summary.md | whole file | Not updated this pass (the Coder's edit call failed). | Update it through tool_calls. |

## Checklist
- [x] Implementation matches the design exactly
- [x] All endpoints, parameters, and response shapes are correct
- [x] All error cases are handled as specified in design section 7 (via Wagtail's permission policy)
- [x] No silent failures or swallowed exceptions
- [x] All inputs are validated before use
- [x] Passwords/secrets are never logged or returned
- [x] Authentication/authorization is enforced (Wagtail ModelViewSet permission policy)
- [x] No string-interpolated database queries
- [x] No sensitive data in error messages
- [x] Code matches the existing style
- [x] Functions are small and single-purpose
- [x] No dead code or unnecessary complexity
- [x] Type annotations are present
- [x] Maintainable
- [x] Magic numbers/strings extracted (STATUS_CHOICES)
- [x] Error messages are clear
- [x] Only files in the design scope modified
- [x] No undocumented out-of-scope changes
- [ ] Runtime check passed (FAILED)

## Regression risk areas
- cart/tests/test_checkout_payment.py::OrderAdminTest (list shows 'PayPal (mock)' and payment_reference; inspect view).
- checkout_view order creation: status is 'paid' or 'new', and order_number is assigned after the first save.
- Migration 0002 backfill on existing rows (order_number uniqueness, status, status_changed_at).
- Admin list search (?q=BK-...), status filter and created-date range filter (DateRangePickerWidget).
- Status edit via /admin/orders/edit/<pk>/ stamps status_changed_at; add/delete views disabled.
- Access denied for anonymous users and users without cart.view_order / cart.change_order.
