from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from bakerydemo.cart.models import Order
from bakerydemo.cart.tests.test_cart import page_text
from bakerydemo.cart.tests.test_checkout_payment import PaymentCheckoutBase


def make_order(email="ada@example.com", status="new", **extra):
    data = {
        "billing_email": email,
        "billing": {"billing_name": "Ada Lovelace", "billing_city": "Londonia"},
        "delivery": {"delivery_name": "Grace Hopper", "delivery_city": "Arlington"},
        "lines": [
            {
                "title": "Rye loaf",
                "quantity": 3,
                "unit_price": "2.50",
                "line_total": "7.50",
            }
        ],
        "total": Decimal("7.50"),
        "currency": "EUR",
        "payment_provider": "paypal",
        "payment_method_label": "PayPal (mock)",
        "payment_status": "paid",
        "payment_reference": "MOCK-PAYPAL-REF1",
        "status": status,
    }
    data.update(extra)
    return Order.objects.create(**data)


class OrderAdminBase(TestCase):
    def setUp(self):
        self.admin = get_user_model().objects.create_superuser(
            "order-admin", "order-admin@example.com", "pw"
        )
        self.client.force_login(self.admin)


class OrderModelTest(TestCase):
    def test_order_number_format_after_create(self):
        order = make_order()
        self.assertEqual(order.order_number, f"BK-{order.pk:06d}")
        order.refresh_from_db()
        self.assertEqual(order.order_number, f"BK-{order.pk:06d}")

    def test_order_numbers_are_unique(self):
        first, second = make_order(), make_order()
        self.assertNotEqual(first.order_number, second.order_number)

    def test_default_status_is_new_and_timestamped_on_create(self):
        order = make_order()
        order.refresh_from_db()
        self.assertEqual(order.status, "new")
        self.assertIsNotNone(order.status_changed_at)

    def test_ac3_status_change_updates_timestamp(self):
        order = make_order()
        past = timezone.now() - timedelta(days=1)
        Order.objects.filter(pk=order.pk).update(status_changed_at=past)
        order = Order.objects.get(pk=order.pk)
        order.status = "preparing"
        order.save()
        order.refresh_from_db()
        self.assertEqual(order.status, "preparing")
        self.assertGreater(order.status_changed_at, past)

    def test_ac3_save_without_status_change_keeps_timestamp(self):
        order = make_order()
        past = timezone.now() - timedelta(days=1)
        Order.objects.filter(pk=order.pk).update(status_changed_at=past)
        order = Order.objects.get(pk=order.pk)
        order.payment_reference = "OTHER"
        order.save()
        order.refresh_from_db()
        self.assertEqual(order.status_changed_at, past)

    def test_save_with_update_fields_status_stamps_timestamp(self):
        order = make_order()
        past = timezone.now() - timedelta(days=1)
        Order.objects.filter(pk=order.pk).update(status_changed_at=past)
        order = Order.objects.get(pk=order.pk)
        order.status = "delivered"
        order.save(update_fields=["status"])
        order.refresh_from_db()
        self.assertGreater(order.status_changed_at, past)

    def test_str_uses_order_number(self):
        order = make_order()
        self.assertEqual(str(order), order.order_number)


class OrderListTest(OrderAdminBase):
    def test_ac1_list_shows_number_date_total_and_status(self):
        order = make_order()
        response = self.client.get(reverse("orders:index"))
        self.assertEqual(response.status_code, 200)
        text = page_text(response)
        self.assertIn(order.order_number, text)
        self.assertIn("7.50", text)
        self.assertIn("New", text)
        self.assertIn(order.created_at.strftime("%Y"), text)
        self.assertIn("ada@example.com", text)

    def test_ac1_list_shows_multiple_orders(self):
        first = make_order("a@example.com")
        second = make_order("b@example.com", status="paid")
        text = page_text(self.client.get(reverse("orders:index")))
        self.assertIn(first.order_number, text)
        self.assertIn(second.order_number, text)
        self.assertIn("Paid", text)

    def test_ac2_search_by_order_number_returns_only_that_order(self):
        first = make_order("a@example.com")
        second = make_order("b@example.com")
        response = self.client.get(reverse("orders:index"), {"q": first.order_number})
        self.assertEqual(response.status_code, 200)
        text = page_text(response)
        self.assertIn(first.order_number, text)
        self.assertNotIn(second.order_number, text)

    def test_search_by_billing_email(self):
        first = make_order("alpha@example.com")
        second = make_order("beta@example.com")
        text = page_text(
            self.client.get(reverse("orders:index"), {"q": "alpha@example.com"})
        )
        self.assertIn(first.order_number, text)
        self.assertNotIn(second.order_number, text)

    def test_search_without_match_returns_200_and_no_orders(self):
        order = make_order()
        response = self.client.get(reverse("orders:index"), {"q": "BK-999999"})
        self.assertEqual(response.status_code, 200)
        self.assertNotIn(order.order_number, page_text(response))

    def test_status_filter_narrows_list(self):
        new_order = make_order("a@example.com", status="new")
        paid_order = make_order("b@example.com", status="paid")
        text = page_text(self.client.get(reverse("orders:index"), {"status": "paid"}))
        self.assertIn(paid_order.order_number, text)
        self.assertNotIn(new_order.order_number, text)

    def test_created_date_range_filter_narrows_list(self):
        old = make_order("old@example.com")
        recent = make_order("recent@example.com")
        Order.objects.filter(pk=old.pk).update(
            created_at=timezone.now() - timedelta(days=30)
        )
        after = (timezone.now() - timedelta(days=2)).date().isoformat()
        response = self.client.get(reverse("orders:index"), {"created_at_from": after})
        self.assertEqual(response.status_code, 200)
        text = page_text(response)
        self.assertIn(recent.order_number, text)
        self.assertNotIn(old.order_number, text)

        before = (timezone.now() - timedelta(days=20)).date().isoformat()
        text = page_text(
            self.client.get(reverse("orders:index"), {"created_at_to": before})
        )
        self.assertIn(old.order_number, text)
        self.assertNotIn(recent.order_number, text)


class OrderInspectTest(OrderAdminBase):
    def test_ac5_inspect_shows_all_order_details(self):
        order = make_order()
        response = self.client.get(reverse("orders:inspect", args=[order.pk]))
        self.assertEqual(response.status_code, 200)
        text = page_text(response)
        for expected in (
            order.order_number,
            "ada@example.com",
            "Ada Lovelace",
            "Londonia",
            "Grace Hopper",
            "Arlington",
            "Rye loaf",
            "3 x Rye loaf",
            "7.50",
            "MOCK-PAYPAL-REF1",
            "PayPal (mock)",
            "New",
        ):
            self.assertIn(expected, text)

    def test_inspect_unknown_pk_returns_404(self):
        response = self.client.get(reverse("orders:inspect", args=[99999]))
        self.assertEqual(response.status_code, 404)


class OrderEditTest(OrderAdminBase):
    def test_ac3_post_status_preparing_saves_and_stamps_time(self):
        order = make_order()
        past = timezone.now() - timedelta(days=1)
        Order.objects.filter(pk=order.pk).update(status_changed_at=past)
        response = self.client.post(
            reverse("orders:edit", args=[order.pk]), {"status": "preparing"}
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], reverse("orders:index"))
        order.refresh_from_db()
        self.assertEqual(order.status, "preparing")
        self.assertGreater(order.status_changed_at, past)

    def test_edit_form_get_returns_200_with_status_field(self):
        order = make_order()
        response = self.client.get(reverse("orders:edit", args=[order.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'name="status"')

    def test_edit_invalid_status_rerenders_form_with_error(self):
        order = make_order()
        response = self.client.post(
            reverse("orders:edit", args=[order.pk]), {"status": "bogus"}
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("Select a valid choice", page_text(response))
        order.refresh_from_db()
        self.assertEqual(order.status, "new")

    def test_edit_unknown_pk_returns_404(self):
        response = self.client.get(reverse("orders:edit", args=[99999]))
        self.assertEqual(response.status_code, 404)

    def test_edit_does_not_change_payment_status(self):
        order = make_order()
        self.client.post(
            reverse("orders:edit", args=[order.pk]),
            {"status": "cancelled", "payment_status": "failed"},
        )
        order.refresh_from_db()
        self.assertEqual(order.status, "cancelled")
        self.assertEqual(order.payment_status, "paid")


class OrderPermissionTest(TestCase):
    def setUp(self):
        self.order = make_order("secret-buyer@example.com")
        self.user = get_user_model().objects.create_user("plain", "p@example.com", "pw")
        self.user.user_permissions.add(
            Permission.objects.get(
                content_type__app_label="wagtailadmin", codename="access_admin"
            )
        )

    def grant_view(self):
        self.user.user_permissions.add(
            Permission.objects.get(
                content_type__app_label="cart", codename="view_order"
            )
        )

    def assert_denied(self, response):
        self.assertIn(response.status_code, (302, 403))
        content = response.content.decode()
        self.assertNotIn(self.order.order_number, content)
        self.assertNotIn("secret-buyer@example.com", content)

    def test_ac4_user_without_order_permission_denied_on_index(self):
        self.client.force_login(self.user)
        self.assert_denied(self.client.get(reverse("orders:index")))

    def test_ac4_user_without_order_permission_denied_on_inspect(self):
        self.client.force_login(self.user)
        self.assert_denied(
            self.client.get(reverse("orders:inspect", args=[self.order.pk]))
        )

    def test_ac4_user_without_order_permission_cannot_edit(self):
        self.client.force_login(self.user)
        response = self.client.post(
            reverse("orders:edit", args=[self.order.pk]), {"status": "cancelled"}
        )
        self.assertIn(response.status_code, (302, 403))
        self.order.refresh_from_db()
        self.assertEqual(self.order.status, "new")

    def test_ac4_anonymous_redirected_to_login(self):
        response = self.client.get(reverse("orders:index"))
        self.assertEqual(response.status_code, 302)
        self.assertIn("login", response["Location"])
        self.assertNotIn(self.order.order_number, response.content.decode())

    def test_ac4_user_with_view_permission_gets_200(self):
        self.grant_view()
        self.client.force_login(self.user)
        response = self.client.get(reverse("orders:index"))
        self.assertEqual(response.status_code, 200)
        self.assertIn(self.order.order_number, page_text(response))

    def test_view_only_user_cannot_change_status(self):
        self.grant_view()
        self.client.force_login(self.user)
        self.client.post(
            reverse("orders:edit", args=[self.order.pk]), {"status": "cancelled"}
        )
        self.order.refresh_from_db()
        self.assertEqual(self.order.status, "new")


class CheckoutStatusTest(PaymentCheckoutBase):
    def test_checkout_creates_paid_order_with_number_and_timestamp(self):
        self.with_item()
        self.valid_post()
        order = Order.objects.get()
        self.assertEqual(order.status, "paid")
        self.assertEqual(order.order_number, f"BK-{order.pk:06d}")
        self.assertIsNotNone(order.status_changed_at)
