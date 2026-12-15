import socket
from decimal import Decimal
from unittest import mock

from django.test import SimpleTestCase

from bakerydemo.payments import (
    PaymentProvider,
    PaymentResult,
    get_provider,
    provider_choices,
    register_provider,
)
from bakerydemo.payments import registry as registry_module
from bakerydemo.payments.mock_paypal import MockPayPalProvider


class FakeProvider(PaymentProvider):
    key = "fake"
    label = "Fake"

    def charge(self, amount, currency, description):
        return PaymentResult(True, "paid", "FAKE-1", self.key)


class RegistryRestoreMixin:
    def setUp(self):
        super().setUp()
        saved = dict(registry_module._PROVIDERS)
        self.addCleanup(self._restore, saved)

    @staticmethod
    def _restore(saved):
        registry_module._PROVIDERS.clear()
        registry_module._PROVIDERS.update(saved)


class MockPayPalProviderTest(RegistryRestoreMixin, SimpleTestCase):
    def charge(self):
        return get_provider("paypal").charge(Decimal("4.50"), "EUR", "Test")

    def test_mock_charge_returns_paid_success_with_mock_reference(self):
        result = self.charge()
        self.assertTrue(result.success)
        self.assertEqual(result.status, "paid")
        self.assertTrue(result.reference.startswith("MOCK-PAYPAL-"))
        self.assertEqual(result.provider_key, "paypal")

    def test_mock_charge_references_are_unique(self):
        self.assertNotEqual(self.charge().reference, self.charge().reference)

    def test_mock_provider_key_and_label(self):
        provider = get_provider("paypal")
        self.assertIsInstance(provider, MockPayPalProvider)
        self.assertEqual(provider.label, "PayPal (mock)")

    def test_ac1_charge_makes_no_network_connection(self):
        with mock.patch.object(socket.socket, "connect", side_effect=OSError("no")):
            result = self.charge()
        self.assertTrue(result.success)

    def test_payment_result_is_immutable(self):
        result = self.charge()
        with self.assertRaises(AttributeError):
            result.success = False

    def test_provider_interface_is_abstract(self):
        with self.assertRaises(TypeError):
            PaymentProvider()


class RegistryTest(RegistryRestoreMixin, SimpleTestCase):
    def test_paypal_is_registered_by_default(self):
        self.assertIn(("paypal", "PayPal (mock)"), provider_choices())

    def test_ac3_registered_fake_provider_is_returned_and_listed(self):
        register_provider(FakeProvider)
        self.assertIsInstance(get_provider("fake"), FakeProvider)
        self.assertIn(("fake", "Fake"), provider_choices())
        self.assertIn(("paypal", "PayPal (mock)"), provider_choices())

    def test_register_provider_returns_the_class(self):
        self.assertIs(register_provider(FakeProvider), FakeProvider)

    def test_unknown_provider_raises_error(self):
        with self.assertRaises(registry_module.UnknownProviderError):
            get_provider("does-not-exist")

    def test_registry_is_clean_in_a_fresh_test(self):
        self.assertNotIn("fake", dict(provider_choices()))
