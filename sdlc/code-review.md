# Code review

## Verdict
REJECTED

## Summary
The orders app, the atomic save, the clear-after-commit and the session-gated confirmation view match the design. Two blocking problems remain. First, `app/bakerydemo/cart/models.py` on disk still defines the old `cart.Order` model, although the build summary says it was removed. Migration `cart/0002_delete_order` deletes that model, so state and models disagree and `makemigrations --check` would propose a `cart/0003` that recreates it. Second, the runtime check is FAILED and is treated as ground truth. The 200 on the probe looks like a probe that followed the redirect (the service log shows 302 then GET /), but it has to be re-run and pass.

## Findings
| Severity | File | Line / area | Issue | Suggested fix |
|---|---|---|---|---|
| critical | bakerydemo/cart/models.py | whole file | The file still contains the full `Order` model (JSON billing/delivery/lines). The design and build summary require it to be removed. It conflicts with migration `cart/0002_delete_order` and makes `makemigrations --check` fail (generates cart/0003 "Create model Order"). The summary's claim "removed, module docstring only" does not match the file. | Replace the content with a module docstring only (no model). Re-run `makemigrations --check` and the tests. |
| critical | sdlc/runtime-check.md | probe `confirmation-unknown-order-redirects-home` | Runtime check FAILED: GET /cart/confirmation/BK-NOSUCH99/ returned HTTP 200, expected 302. The service log shows 302 followed by GET /, so the probe probably followed the redirect, but this is not verified. | Re-run the runtime check with redirects not followed (or expect the final 200 on home) and get a PASSED result. |
| minor | bakerydemo/orders/models.py | save() | Retry loop is correct; the `self.pk = None` reset is harmless. | None needed. |
| nit | bakerydemo/cart/views.py | order_confirmation_view | Literal "/" redirect, as allowed by the design. | None. |

## Checklist
- [ ] Implementation matches the design exactly (cart.Order not removed)
- [x] Endpoints, parameters and response shapes are correct
- [x] Error cases handled as in design section 7
- [x] No silent failures or swallowed exceptions
- [x] Inputs validated (form, session gate)
- [x] No secrets logged or returned
- [x] Authorization: confirmation page is session-gated
- [x] No string-interpolated queries
- [x] Style consistent with the codebase
- [x] Small, single-purpose functions
- [ ] No dead code (old cart.Order is dead and conflicting)
- [x] Type annotations present
- [x] Named constants for magic values
- [x] Scope: only design files changed

## Regression risk areas
- cart/models.py and cart/migrations/0002_delete_order.py: makemigrations --check and migrate from scratch.
- cart/views.py checkout_view: success, payment failure, form error and DB error paths; cart untouched on failure and empty after success (AC-3, AC-4).
- cart/wagtail_hooks.py: admin `orders` namespace, list and inspect views.
- Existing cart/tests/test_checkout_payment.py and test_checkout.py use the old model and redirect.
- Confirmation view: mismatched session or unknown number gives 302 to `/`; non-GET gives 405.
- Price snapshot (AC-5): changing a bread price does not change old OrderItems.
