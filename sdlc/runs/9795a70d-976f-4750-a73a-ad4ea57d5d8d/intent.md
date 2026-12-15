# Mock PayPal payment method

### Goal

Selecting PayPal at checkout runs a mocked payment flow so the end-to-end journey can be demonstrated without a real PayPal integration.

### Scope

- When the visitor selects PayPal and submits checkout, a mock payment service returns a successful payment result with a generated transaction reference.
- The payment step sits behind a small payment-provider interface so a real PayPal provider can replace the mock later.
- The mock result is stored with the order as payment status and reference.

### Constraints

- No call to any external PayPal API and no PayPal credentials are required.
- The mock must be clearly labelled as mock in code and in the order record.
- Code references: new module under bakerydemo/ (for example bakerydemo/payments/); the checkout view from the checkout story.

### Acceptance criteria

- AC-1: Given a valid checkout form with PayPal selected, When the visitor submits, Then the mock provider is called and no external network request is made.
- AC-2: Given the mock provider runs, When it returns, Then the order payment status is set to paid and a transaction reference is saved with the order.
- AC-3: Given the payment provider interface, When a second provider class is registered, Then the checkout uses it without changes to the checkout view.
- AC-4: Given the mock is used, When the admin views the order, Then the payment method is shown as PayPal (mock).

### Non-goals

- Real PayPal sandbox or production integration.
- Refunds, partial payments or webhooks.
