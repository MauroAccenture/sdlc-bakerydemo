# Code review

## Verdict
REJECTED

## Summary
The orders app, atomic checkout save, Cart.clear(), session-gated confirmation view, admin hook and template match the design. However, `app/bakerydemo/cart/models.py` as read from disk still contains the full old `class Order`. The build summary claims it was removed ("module now only a docstring"). With the class still present, the cart app's model state conflicts with migration `cart/0002_delete_order`, so `makemigrations --check` will report a pending migration. That was the exact defect this pass was meant to fix. The runtime check is also FAILED. The failing probe looks like a probe artifact: the log shows a 302 followed by GET / returning 200. Runtime FAILED is treated as ground truth, so it still blocks.

## Findings
| Severity | File | Line / area | Issue | Suggested fix |
|---|---|---|---|---|
| critical | bakerydemo/cart/models.py | whole file | The old `class Order` (JSONField billing/delivery/lines) is still present, contradicting the build summary. Model state conflicts with `cart/0002_delete_order`, and `makemigrations --check` will fail (pending `cart/0003_initial`). Two `Order` models also exist (cart and orders). | Remove the class so the module is only a docstring or empty. Re-run `makemigrations --check --noinput`. Verify by re-reading the file. |
| critical | sdlc/runtime-check.md | probe `confirmation-unknown-order-redirects-home` | Runtime verdict FAILED: expected 302, got 200. The service log shows the view returned 302 and the client followed it to `/`, so this is likely a probe misconfiguration. | Fix the probe to not follow redirects (or expect the final 200 on `/`), then re-run the runtime check to a PASS. No view change is needed. |
| minor | bakerydemo/orders/models.py | `save()` | Any IntegrityError (not only an order_number collision) is retried up to 5 times before being re-raised. Harmless but not specific. | Optional: only retry when the error concerns order_number. |
| nit | bakerydemo/cart/views.py | `order_confirmation_view` | Hard-coded `"/"` redirect, consistent with the design. | None. |

## Checklist
- [ ] Implementation matches the design exactly (cart/models.py not cleaned)
- [x] Endpoints, parameters and response shapes are correct
- [x] Error cases handled as in design section 7
- [x] No silent failures or swallowed exceptions (DatabaseError is logged)
- [x] Inputs validated (form, session gate)
- [x] No secrets logged or returned
- [x] Confirmation page is gated by the session order number
- [x] ORM only, no string-interpolated queries
- [x] No sensitive data in error messages
- [ ] Build gate (`makemigrations --check` expected to fail)
- [x] Functions are small and single-purpose
- [ ] No dead code (stale cart `Order` model remains)
- [x] Type annotations present
- [x] Order number constants extracted
- [x] Scope matches the design; no unplanned changes

## Regression risk areas
- cart/models.py and the cart migrations (0001 then 0002): confirm `makemigrations --check` and a fresh `migrate` both succeed.
- bakerydemo/cart/views.py `checkout_view`: success, invalid form, payment failure and DB failure paths. The cart must stay intact on failure and be cleared on success.
- Confirmation view: session mismatch redirects to `/`, a matching session returns 200, and a refresh is safe.
- Wagtail admin OrderViewSet (`orders` namespace): list, inspect and edit views.
- Existing tests in cart/tests/test_checkout_payment.py and test_checkout.py that reference the old `cart.models.Order`, the old redirect or the old flash message.
- AC-5: changing a bread price in the admin after an order must leave the OrderItem prices unchanged.
