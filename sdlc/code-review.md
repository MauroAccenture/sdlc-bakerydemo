# Code review

## Verdict
REJECTED

## Summary
The implementation matches the design. The orders app, models, migrations, atomic save, clear-after-commit, session-gated confirmation view, admin hook and template are all correct on reading. The one blocker is that sdlc/runtime-check.md reports FAILED, and the pipeline rule treats that as ground truth. The failed probe is `confirmation-unknown-order-redirects-home`: it expected 302 and got 200. The service log shows the server returned `GET /cart/confirmation/BK-NOSUCH99/ 302`, followed by `GET / 200`. That suggests the probe client followed the redirect, which would be a probe configuration problem and not a code defect. I cannot confirm that from the code. The runtime check must be re-run with redirects disabled, or the probe expectation corrected, so that it passes.

## Findings
| Severity | File | Line / area | Issue | Suggested fix |
|---|---|---|---|---|
| critical | sdlc/runtime-check.md | probe `confirmation-unknown-order-redirects-home` | Runtime check FAILED: GET /cart/confirmation/BK-NOSUCH99/ -> HTTP 200, expected [302]. The server log shows a 302 followed by GET / 200, so the probe probably followed the redirect. | Re-run the runtime check with the probe not following redirects (or expect the final 200 at `/`). If it still fails, investigate the view. |
| minor | bakerydemo/cart/views.py | checkout_view success branch | The payment is charged before the order is saved, so a DB failure leaves a charged payment with no order. This follows the design and is not a defect to fix here. | Optional: record as a known risk. |
| nit | bakerydemo/orders/migrations/0001_initial.py | formatting | The generated migration uses single quotes and an empty dependencies list. ruff format --check reportedly passes. | None. |

## Checklist
- [x] Implementation matches the design exactly
- [x] All endpoints, parameters, and response shapes are correct
- [x] All error cases are handled as specified in design section 7
- [x] No silent failures or swallowed exceptions
- [x] All inputs are validated before use
- [x] Passwords/secrets are never logged or returned in responses
- [x] Authentication/authorization is enforced where the design requires it (session-gated confirmation)
- [x] No string-interpolated database queries
- [x] No sensitive data in error messages
- [x] Code matches the existing style
- [x] Functions are small and single-purpose (the checkout_view success branch is long but acceptable)
- [x] No dead code or unnecessary complexity
- [x] Type annotations are present
- [x] Magic numbers/strings are extracted to named constants
- [x] Error messages are clear and actionable
- [x] Coder only modified files in the design's scope
- [x] No undocumented out-of-scope changes
- [ ] Runtime check passed (FAILED; see the critical finding)

## Regression risk areas
- cart/tests/test_checkout.py and cart/tests/test_checkout_payment.py assert the old redirect, flash message and cart.models.Order. The Tester must update them.
- Admin OrderViewSet tests (namespace `orders`, list/inspect fields).
- Cart count and cart emptiness after checkout (AC-3), and Cart.clear().
- Failed payment and invalid form: the cart is kept and no Order is created (AC-4).
- Price snapshot immutability after a bread price change (AC-5).
- Migration cart/0002_delete_order together with orders/0001_initial.
- Confirmation view: session mismatch or unknown number redirects to `/`, and non-GET returns 405.
