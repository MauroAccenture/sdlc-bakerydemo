"""MOCK: no call to PayPal. Always succeeds, makes no network request."""

from decimal import Decimal
from uuid import uuid4

from bakerydemo.payments.base import PaymentProvider, PaymentResult
from bakerydemo.payments.registry import register_provider


@register_provider
class MockPayPalProvider(PaymentProvider):
    """MOCK: no call to PayPal. Returns a paid result with a generated reference."""

    key = "paypal"
    label = "PayPal (mock)"

    def charge(self, amount: Decimal, currency: str, description: str) -> PaymentResult:
        return PaymentResult(
            True,
            "paid",
            f"MOCK-PAYPAL-{uuid4().hex[:12].upper()}",
            self.key,
            "Mock payment, no real PayPal call",
        )
