# Code review

## Verdict
APPROVED

## Summary
The implementation matches the design. `OrderItem` is a snapshot model with no FK to `BreadPage`. The migration is a CreateModel plus an idempotent, defensive backfill with a noop reverse. `checkout_view` creates the Order and its items inside `transaction.atomic()`. It clears the purchased lines only after the block commits, stores `last_order_number` in the session and redirects to the new GET-only confirmation view. The confirmation view only shows the order held in the session and otherwise redirects to the cart, so there is no leak through URL guessing. The payment-failure and form-error paths are unchanged, so no order is created and the cart stays intact. The runtime check PASSED, but its probes are weak: the POST probe returned 403, which looks like CSRF rejection and so did not exercise checkout. The two existing test files that asserted the old behaviour were updated and documented as confirmed 3b candidates. No company guidelines apply (the design found none).

## Findings
| Severity | File | Line / area | Issue | Suggested fix |
|---|---|---|---|---|
| minor | bakerydemo/cart/templates/cart/order_confirmation.html | file location | The design asked for the template next to `checkout.html` (`bakerydemo/templates/cart/`). It was placed in `bakerydemo/cart/templates/cart/`. It resolves because `APP_DIRS` is True, and the deliverable path lists it there. | Optional: move it next to `checkout.html` for consistency. |
| minor | sdlc/runtime-check.md | probes | The POST probe returned 403 (probably CSRF), so the checkout path was not verified at runtime. The GET probe ended at 200, probably after following the redirect. | The Tester should cover the real flow with the Django test client. |

## Checklist
- [x] Implementation matches the design exactly
- [x] All endpoints, parameters, and response shapes are correct
- [x] All error cases are handled as specified in design section 7
- [x] No silent failures or swallowed exceptions
- [x] All inputs are validated before use
- [x] Passwords/secrets are never logged or returned in responses
- [x] Authentication/authorization is enforced where the design requires it (none required; the session check protects the confirmation page)
- [x] No string-interpolated database queries
- [x] No sensitive data in error messages
- [x] Code matches the existing style (the Coder reports ruff clean)
- [x] Functions are small and single-purpose
- [x] No dead code or unnecessary complexity
- [x] Type annotations are present and correct
- [x] New team member could understand this in 6 months
- [x] Magic numbers/strings are extracted to named constants (acceptable here)
- [x] Error messages are clear and actionable
- [x] Coder only modified files in the design's scope or confirmed 3b candidates
- [x] Out-of-scope changes are documented in build-summary.md
- [x] Regression risk areas identified
- [x] No undocumented out-of-scope changes

## Regression risk areas
- `bakerydemo/cart/views.py` `checkout_view`:
  - A successful POST must create the Order and the OrderItems, clear the cart and redirect to `/cart/checkout/complete/`.
  - A payment failure or an invalid form must leave the cart intact and create no Order.
  - An empty cart must redirect to `/cart/`.
- `order_confirmation_view`:
  - It must return 200 with the order number and the home link when the session matches.
  - It must redirect to `/cart/` without a session or with an unknown number.
  - It must return 405 on POST.
- The `cart_count` header tag must show 0 after checkout (AC-3).
- Snapshot behaviour (AC-5): changing a `BreadPage` price after the order must not change the `OrderItem` values.
- Migration `0003`: a backfill on existing Orders with valid and malformed `lines`, and re-running it without duplicating items.
- The updated `test_checkout.py` and `test_checkout_payment.py`.
- The Wagtail admin `items_display`, which still depends on the JSON `Order.lines`.
