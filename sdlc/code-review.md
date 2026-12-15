I'm rejecting this change because the runtime check FAILED, and I can't treat that failure as passed. I did not write sdlc/code-review.md, because no write_file call has been made in this turn.

The failed probe was `confirmation-unknown-order-redirects-home`. It sent GET /cart/confirmation/BK-NOSUCH99/ and reported HTTP 200 where it expected 302.

The evidence suggests the code is not at fault:
- The service log shows `"GET /cart/confirmation/BK-NOSUCH99/" 302 0`.
- The 200 body is the home page, so the probe client most likely followed the redirect to `/`.
- `order_confirmation_view` returns `HttpResponseRedirect("/")` on a session mismatch, which matches design section 7.

The probe was meant to be a pass-through, but its result is the final status after redirects. That makes this probably a harness or probe-configuration problem. Even so, a FAILED runtime check is ground truth, and no passing run exists to override it.

Required fix: re-run the runtime check with the probe not following redirects, or expecting a final 200 on the home page. The code needs no change for this probe.

Review of the code itself:
- **Views and models:** `checkout_view` and the models match the design. The save is atomic, the cart is cleared only after commit, and the confirmation view is session-gated.
- **Unchecked risks:** I did not read the other changed files (migrations, `session_cart.py`, `urls.py`, `wagtail_hooks.py`, the template, `settings/base.py`). I also did not check the required-deliverables files. The Coder says lint and `makemigrations --check` pass, and I haven't confirmed that.
- **Guidelines:** the design consulted none, and I did not run `search_restricted`.

**Findings**

| Severity | File | Area | Issue | Suggested fix |
|---|---|---|---|---|
| critical | sdlc/runtime-check.md | probe `confirmation-unknown-order-redirects-home` | Runtime check FAILED: the probe got 200 where it expected 302. | Fix the probe so it does not follow redirects, then re-run until the check passes. |
| minor | bakerydemo/orders/models.py | `Order.save()` retry | After an `IntegrityError` the code resets `pk` and `_state.adding`. This also catches collisions unrelated to `order_number`, and the final raise is re-raised unchanged. It works and is acceptable. | None required. |

**Regression risk areas for the Tester**
- The `cart.tests.test_checkout` tests that assert the old redirect and flash message (around lines 218, 239 and 253).
- `test_checkout_payment.py`, which still imports `cart.models.Order`.
- The admin `OrderViewSet` (`orders` namespace) now backed by `orders.Order`.
- The `cart/0002_delete_order` migration and the `orders/0001_initial` migration.
- `Cart.clear()` and the cart count showing 0 after an order.
- The confirmation view with a session mismatch or an unknown order number, which should return 302 to `/`.
- AC-4 (payment failure keeps the cart) and AC-5 (price snapshots survive a price change).

REJECTED
