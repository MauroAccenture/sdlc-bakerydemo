from abc import ABC, abstractmethod
from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class PaymentResult:
    """Outcome of a charge attempt."""

    success: bool
    status: str  # "paid" or "failed"
    reference: str
    provider_key: str
    message: str = ""


class PaymentProvider(ABC):
    """Interface every payment provider implements."""

    key: str
    label: str

    @abstractmethod
    def charge(self, amount: Decimal, currency: str, description: str) -> PaymentResult:
        """Charge ``amount`` and return the result."""
