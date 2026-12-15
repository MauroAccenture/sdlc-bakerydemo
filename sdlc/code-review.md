# Code review

## Verdict
REJECTED

## Summary
The orders app, atomic save, cart clearing and confirmation view match the design. However, `app/bakerydemo/cart/models.py` as read from disk still contains the full old `Order` class. The build summary says it was removed and left as a docstring only. Migration `cart/0002_delete_order` deletes that model, so model state and migrations disagree, and `makemigrations --check` should report changes. The claimed "No changes detected" is not backed by the file on disk. The runtime check is FAILED. Its single failing probe is probably a probe-configuration issue, since the service log shows the view returned 302. Under the pipeline rules the failed runtime check is ground truth and blocks approval.

## Findings
| Severity | File | Line / area | Issue | Suggested fix |
|---|---|---|---|---|
| critical | bakerydemo/cart/models.py | whole file | The old `cart.Order` class is still present, contrary to the design (section 3) and the build summary. This conflicts with migration `0002_delete_order`, which drops the model. `makemigrations --check` should therefore fail, and the stale `cart_order` model would remain registered. | Remove the class so the module holds only a docstring. Re-run `makemigrations --check --noinput` and confirm the file content. |
| critical | sdlc/runtime-check.md | probe `confirmation-unknown-order-redirects-home` | Runtime check FAILED: GET `/cart/confirmation/BK-NOSUCH99/` returned HTTP 200 where 302 was expected. The service log shows the view returned 302 and the client followed the redirect to `/`. This looks like a probe that follows redirects, not a view defect, but a FAILED runtime check is ground truth. | Fix the probe so it does not follow redirects, or expect 200 on `/`. Re-run the runtime check until it passes. |
| minor | build summary | Verification | The summary claims the lint and migration gates passed after the edit, but the file on disk contradicts it. | Re-verify after the real edit. |
| minor | bakerydemo/orders/migrations/0001_initial.py | formatting | The generated migration uses single quotes and an empty `dependencies = [\n    ]`. `ruff format --check` may flag it unless migrations are excluded. | Run `ruff format` or confirm migrations are excluded. |
| nit | bakerydemo/orders/models.py | `Order.save` | A retry on any `IntegrityError` could mask a non-uniqueness integrity failure for up to 5 attempts. It is still re-raised at the end. | Optional: narrow the handling to the unique-constraint case. |

## Checklist
- [ ] Implementation matches the design exactly (cart/models.py not cleaned)
- [x] Endpoints, parameters and response shapes are correct
- [x] Error cases handled per design section 7
- [x] No silent failures (DatabaseError is logged and shown as a form error)
- [x] Inputs validated (CheckoutForm)
- [x] No secrets logged or returned
- [x] Confirmation page gated by the session order number
- [x] ORM only, no string-interpolated queries
- [ ] Style and gates verified (the claim is contradicted by the file on disk)
- [x] Functions small and single-purpose
- [ ] No dead code (the stale `cart.Order` remains)
- [x] Type annotations present
- [x] Scope: only designed files changed, no unplanned changes
- [ ] Runtime check passed

## Regression risk areas
- `cart/models.py` and migration `cart/0002_delete_order`: confirm the migration state is consistent and `migrate` works from scratch and from an existing DB.
- `cart/views.py` `checkout_view`: success path (order and items saved, cart cleared, redirect), payment failure, invalid form and DB error (cart kept, nothing saved).
- `order_confirmation_view`: session gating, unknown number, non-GET returns 405.
- `cart/wagtail_hooks.py`: the admin `orders` viewset on `orders.Order` (list, inspect, edit) and existing admin tests.
- Existing `cart/tests/test_checkout_payment.py` and `test_checkout.py`: they assert the old model, redirect and flash.
- The cart count after an order (AC-3) and snapshot prices after a price change (AC-5).
