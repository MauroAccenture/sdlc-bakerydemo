from bakerydemo.payments.base import PaymentProvider


class UnknownProviderError(KeyError):
    """Raised when no provider is registered under the requested key."""


_PROVIDERS: dict[str, PaymentProvider] = {}


def register_provider(cls: type[PaymentProvider]) -> type[PaymentProvider]:
    """Register a provider class under its ``key``; usable as a decorator."""
    _PROVIDERS[cls.key] = cls()
    return cls


def get_provider(key: str) -> PaymentProvider:
    try:
        return _PROVIDERS[key]
    except KeyError as exc:
        raise UnknownProviderError(key) from exc


def provider_choices() -> list[tuple[str, str]]:
    return [(key, provider.label) for key, provider in _PROVIDERS.items()]
