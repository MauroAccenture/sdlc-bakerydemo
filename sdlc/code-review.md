# Code review

## Verdict
REJECTED

## Summary
The implementation matches the design: the orders app with Order/OrderItem snapshots, an atomic save, `Cart.clear()` called only after commit, a session-gated confirmation view, the admin hook repointed, and `cart.Order` removed with migration 0002. However, runtime-check.md is FAILED, which the review rules treat as ground truth. The failing probe expected 302 and received 200. The service log shows the app did return 302 for the unknown order and then served `GET /` with 200, so the probe client appears to have followed the redirect. This looks like a probe/harness issue, not an application bug, but it must be resolved by a re-run.

## Findings
| Severity | File | Line / area | Issue | Suggested fix |
|---|---|---|---|---|
| critical | sdlc/runtime-check.md | probe `confirmation-unknown-order-redirects-home` | FAIL: `GET http://127.0.0.1:8100/cart/confirmation/BK-NOSUCH99/ -> HTTP 200, expected [302]`. The service log shows `302 0` followed by `GET / 200`, so the probe likely followed the redirect. | Re-run the runtime check with the probe not following redirects (or expect the final 200 on `/`). Fix the app only if the re-run still fails. |
| minor | bakerydemo/orders/migrations/0001_initial.py | whole file | Generated style (single quotes, empty `dependencies`) differs from ruff format. | Format it if the gate covers migrations; the build summary says `ruff format --check` passed, so it is probably excluded. |
| minor | bakerydemo/orders/models.py | `Order.save()` retry | Retry resets `pk` and `_state.adding`. It is functional, because the unique constraint is the final guard. | Optional simplification. |

## Checklist
- [x] Implementation matches the design
- [x] Endpoints, parameters and response shapes are correct
- [x] Error cases handled (DB error, payment failure, session mismatch)
- [x] No silent failures (DatabaseError is logged and shown)
- [x] Inputs validated (CheckoutForm)
- [x] No secrets logged or returned
- [x] Confirmation page is session-gated
- [x] ORM only, no string-interpolated queries
- [x] No sensitive data in error messages
- [x] Style consistent with the codebase
- [x] No unjustified `any` or missing annotations
- [x] Magic values extracted to constants
- [x] Only files in the design scope were modified
- [ ] Runtime check passed (FAILED, see the critical finding)

## Regression risk areas
- cart/views.py `checkout_view`: invalid form and payment failure must leave the cart and orders untouched.
- Cart emptied and count 0 after a successful order (AC-3).
- Confirmation view: session mismatch or unknown number redirects to `/`; non-GET returns 405.
- Wagtail admin `OrderViewSet` (`orders` namespace) list and inspect views on `orders.Order`.
- Existing tests in cart/tests/test_checkout_payment.py and test_checkout.py that reference the old `cart.Order`, `lines` and the flash messages.
- Migrations: cart 0002_delete_order and orders 0001 apply cleanly on a fresh and an existing DB.
- OrderItem price snapshot unchanged after a bread price edit (AC-5).
