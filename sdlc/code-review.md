# Code review

## Verdict
APPROVED

## Summary
The implementation matches the design. The new `bakerydemo/payments` package has a provider interface, a registry and a mock PayPal provider, and the mock makes no network call. `cart.Order` and its migration match design section 5. `checkout_view` resolves the provider through `get_provider` only, and the form choices are built from the registry, so AC-3 holds. On success it creates the Order with status `paid` and a `MOCK-PAYPAL-...` reference (AC-1, AC-2). The admin viewset shows `payment_method_label`, which is "PayPal (mock)" (AC-4). The failure branch re-renders with an error and stores nothing, as specified. No files outside the design scope were changed. The runtime check only proves that the app starts and serves HTTP 200; it did not exercise checkout or the admin. The Order admin page and a real checkout POST were not run, so those paths are not verified at runtime. No new client-side calls were added. The design found no company guidelines, so none were applied.

## Findings
| Severity | File | Line / area | Issue | Suggested fix |
|---|---|---|---|---|
| minor | bakerydemo/cart/wagtail_hooks.py | OrderViewSet | The add view is enabled by default, but `panels` contains only `payment_status`. An admin who creates an Order there would hit an IntegrityError (null JSONFields) or save an empty order. Orders should only be created by checkout. | Set `add_view_enabled = False`. |
| minor | bakerydemo/cart/migrations/0001_initial.py | formatting | Generated style: single quotes, and an empty `dependencies` list spread over two lines. `ruff format --check .` could fail if migrations are not excluded in the ruff config. | Run `ruff format` on the file, or confirm that migrations are excluded. |
| nit | bakerydemo/cart/views.py | Order.objects.create | The order is created inline in the view. A small helper would shorten `checkout_view`. | Optional: extract `_create_order(...)`. |

## Checklist
- [x] Implementation matches the design
- [x] Endpoints, parameters and response shapes are correct
- [x] Error cases are handled as specified in design section 7
- [x] No silent failures or swallowed exceptions
- [x] Inputs are validated (the form validates `payment_method` against the registry)
- [x] No secrets are logged or returned
- [x] Auth is unchanged (the Wagtail admin viewset is permission-protected by Wagtail)
- [x] No string-interpolated queries
- [x] No sensitive data in error messages
- [x] Code matches the existing style
- [x] Functions are small and single-purpose (the view is a little long, which is a nit)
- [x] No dead code
- [x] Type annotations are present
- [x] Maintainability: the mock is clearly labelled, and constants are acceptable
- [x] Scope: only the design's files were changed
- [x] No undocumented out-of-scope changes

## Regression risk areas
- `bakerydemo/cart/forms.py`: choices are now set in `__init__`. Check that the rendered radio options, `initial="paypal"` and rejection of unknown methods such as "card" still work.
- `bakerydemo/cart/views.py`: a successful POST must still store `session["checkout"]`, flash "Your checkout details have been saved.", redirect to `cart:checkout` and leave the cart intact. An invalid POST must create no Order. A provider failure must give a 200 response, a `payment_method` error, no Order and no session entry.
- Test AC-3 by registering a second provider and posting with its key, without changing the view. Clean up the registry afterwards.
- Test AC-1 by asserting that no socket or network call is made.
- Test AC-2: `payment_status == "paid"` and the reference starts with `MOCK-PAYPAL-`.
- Test AC-4: the Wagtail admin list and inspect pages for orders show "PayPal (mock)". Not yet run at runtime.
- The new cart migration 0001 must apply cleanly on the existing database. The runtime-check `migrate` step passed.
- Session serialisation of `cleaned` data (all strings and booleans, so JSON-safe).
