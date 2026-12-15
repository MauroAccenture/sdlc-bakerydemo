# Code review

## Verdict
REJECTED

## Summary
The implementation matches the design. It adds the orders app with Order and OrderItem models, and a migration that creates them. cart.Order is removed with a DeleteModel migration. Checkout saves the order and items in one transaction, clears the cart only after commit, and redirects to a session-gated confirmation view. The template, URL route, admin hook and Cart.clear() are all in place. I found no code defects. The runtime check, however, is FAILED, and the rules treat that as ground truth, so the verdict is REJECTED. The failing probe is `confirmation-unknown-order-redirects-home`. It expected HTTP 302 and got 200. The service log shows the server returned `GET /cart/confirmation/BK-NOSUCH99/ 302` and then served `GET / 200`. The probe therefore appears to have followed the redirect, which would make this a probe-configuration artifact and not an application bug. I could not confirm that from the code alone, so the failure still blocks. Re-run the runtime check with redirects disabled for that probe, or with the expected status set to 200 and a final URL of `/`.

## Findings
| Severity | File | Line / area | Issue | Suggested fix |
|---|---|---|---|---|
| critical | sdlc/runtime-check.md | probe `confirmation-unknown-order-redirects-home` | Runtime check FAILED: "GET http://127.0.0.1:8100/cart/confirmation/BK-NOSUCH99/ -> HTTP 200, expected [302]". The service log shows the server answered 302 and the client then followed it to `/`, so this is probably a probe artifact. It is still a failed ground-truth step. | Re-run the runtime check with the probe not following redirects. Fix the probe definition if it follows redirects by default. If the re-run passes, the code needs no change. |
| minor | bakerydemo/orders/models.py | `Order.save` retry loop | After an IntegrityError the code resets `self.pk = None`, and the loop has no explicit return after exhausting attempts. This is correct as written, because the last attempt re-raises. A comment would help future readers. | Optional: add a short comment. |
| minor | bakerydemo/cart/views.py | `checkout_view` | Payment is charged before the order is saved. If the DB save fails, the charge has already happened and the visitor is told to retry, which could charge twice. The design specifies this order, so it is noted only. | Out of scope for now. Track it as a follow-up (void or refund on save failure). |

## Checklist
- [x] Implementation matches the design
- [x] Endpoints, parameters and response shapes are correct
- [x] Error cases handled as in design section 7
- [x] No silent failures or swallowed exceptions (DatabaseError is logged)
- [x] Inputs validated (CheckoutForm)
- [x] No secrets logged or returned
- [x] Authorization enforced: the confirmation page is gated by the session order number
- [x] No string-interpolated queries
- [x] No sensitive data in error messages
- [x] Code matches existing style
- [x] Functions are small and single-purpose (checkout_view is long but follows the existing structure)
- [x] No dead code
- [x] Type annotations present
- [x] Magic values extracted to constants (order number alphabet, length, attempts)
- [x] Error messages are clear
- [x] Scope: all files are in the design table; no unplanned changes
- [ ] Runtime check passed (FAILED, see the critical finding)

## Regression risk areas
- bakerydemo/cart/tests/test_checkout_payment.py and test_checkout.py: they may still assert the old redirect to checkout, the flash message and `cart.models.Order`.
- Admin OrderViewSet (`orders` namespace) tests: they now use the orders.Order model.
- Cart count and cart icon after checkout (AC-3).
- Migrations: `cart/0002_delete_order` and `orders/0001_initial` on a fresh DB and on an existing DB.
- Confirmation view: session mismatch, unknown order number and non-GET (405).
- AC-4: no order is created and the cart is kept on payment failure and on form error.
- AC-5: price snapshot is retained after the bread price changes.
