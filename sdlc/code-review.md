# Code review

## Verdict
REJECTED

## Summary
The implementation of models.py, migration 0002, wagtail_hooks.py and views.py matches the design: new fields, save() stamping, backfill, search, status and date filters, list and inspect fields, status edit panel, add/delete views disabled, and checkout sets the initial status. Scope is as planned. The runtime check, however, is FAILED (probe `orders-admin-anonymous-denied`: HTTP 200, expected 302). Per review rules this is ground truth and blocks approval. The service log shows the server did answer `GET /admin/orders/` with 302 and then served `/admin/login/`, so the failure appears to be a probe that follows redirects, not an app defect. The probe or its expectation (for example expecting the final login page, or not following redirects) should be corrected and the runtime check re-run.

## Findings
| Severity | File | Line / area | Issue | Suggested fix |
|---|---|---|---|---|
| critical | sdlc/runtime-check.md | probe orders-admin-anonymous-denied | Runtime check FAILED: GET /admin/orders/ -> HTTP 200, expected [302]. The log shows 302 then login 200, which suggests the probe followed the redirect. The failure is still ground truth. | Fix the probe (no redirect following, or expect 200 with the Sign in page) and re-run the runtime check. If it still fails, investigate. |
| minor | cart/wagtail_hooks.py | search_fields | Search on order_number uses the default icontains. Searching BK-000042 also matches BK-0000421 and longer numbers. AC-2 says only that order is returned. | Consider an exact-match search for order_number. |
| minor | cart/models.py | save() | order_number is assigned with a second UPDATE after the insert. This is not atomic, but it is acceptable and matches the design. | None required. |

## Checklist
- [x] Implementation matches the design
- [x] Endpoints, parameters and response shapes are correct
- [x] Error cases are handled as in design section 7 (Wagtail permission policy)
- [x] No silent failures or swallowed exceptions
- [x] Inputs are validated (choices field, form validation)
- [x] No secrets are logged or returned
- [x] Authorization is enforced through the ModelViewSet permission policy
- [x] No string-interpolated queries
- [x] No sensitive data in error messages
- [x] Style is consistent with the codebase (ruff gates reported clean)
- [x] Functions are small and single-purpose
- [x] No dead code
- [x] Type annotations are present
- [x] Maintainable
- [x] Magic values are named (STATUS_CHOICES)
- [x] Only planned files were modified
- [x] No unplanned changes
- [x] Regression areas identified
- [ ] Runtime check passed (FAILED, probably a probe artifact)

## Regression risk areas
- cart/tests/test_checkout_payment.py::OrderAdminTest (list shows PayPal (mock) and payment_reference; inspect view).
- Anonymous and unauthorised access to /admin/orders/ (AC-4).
- Checkout order creation: status and order_number set.
- Migration 0002 backfill on existing rows.
- Status edit stamps status_changed_at; unchanged status does not.
- Search by order number and billing email; status and date filters.
