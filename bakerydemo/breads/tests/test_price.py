import html
import importlib
import json
from decimal import Decimal
from io import StringIO
from pathlib import Path

from django.apps import apps as django_apps
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.core.management import call_command
from django.db import connection, migrations, models
from django.db.migrations.loader import MigrationLoader
from django.template.loader import render_to_string
from django.urls import reverse
from wagtail.admin.panels import FieldPanel
from wagtail.models import Page, Site
from wagtail.test.utils import WagtailPageTestCase
from wagtail.test.utils.form_data import nested_form_data, streamfield

import bakerydemo
from bakerydemo.breads.models import (
    BreadIngredient,
    BreadPage,
    BreadsIndexPage,
    BreadType,
    Country,
)

MIGRATION_0014 = "bakerydemo.breads.migrations.0014_set_demo_bread_prices"


def page_text(response):
    """Rendered HTML with entities (such as &euro;) decoded."""
    return html.unescape(response.content.decode())


class PriceTestBase(WagtailPageTestCase):
    @classmethod
    def setUpTestData(cls):
        cls.root = Page.get_first_root_node()
        cls.site = Site.objects.create(
            hostname="testserver",
            root_page=cls.root,
            is_default_site=True,
        )
        cls.index = BreadsIndexPage(title="Breads Price", slug="breads-price-test")
        cls.root.add_child(instance=cls.index)
        cls.index.save_revision().publish()

        cls.priced_page = cls._make_bread(
            "Priced loaf", "priced-loaf", price=Decimal("4.50")
        )
        cls.null_page = cls._make_bread("Free loaf", "unpriced-loaf")

    @classmethod
    def _make_bread(cls, title, slug, **kwargs):
        page = BreadPage(title=title, slug=slug, **kwargs)
        cls.index.add_child(instance=page)
        page.save_revision().publish()
        return page

    def setUp(self):
        super().setUp()
        User.objects.create_superuser(
            username="priceadmin", email="price@example.com", password="password"
        )
        self.client.login(username="priceadmin", password="password")

    def _form_data(self, slug, **extra):
        return nested_form_data(
            {
                "title": "Posted bread",
                "slug": slug,
                "body": streamfield([]),
                "action-publish": "Publish",
                **extra,
            }
        )

    def _add_url(self):
        return reverse(
            "wagtailadmin_pages:add", args=("breads", "breadpage", self.index.id)
        )


class PriceModelTest(PriceTestBase):
    def test_ac1_field_is_decimal_with_two_places_not_float(self):
        field = BreadPage._meta.get_field("price")
        self.assertIsInstance(field, models.DecimalField)
        self.assertNotIsInstance(field, models.FloatField)
        self.assertEqual(field.decimal_places, 2)
        self.assertEqual(field.max_digits, 6)

    def test_ac1_field_is_optional(self):
        field = BreadPage._meta.get_field("price")
        self.assertTrue(field.null)
        self.assertTrue(field.blank)

    def test_ac1_decimal_price_is_stored(self):
        self.priced_page.refresh_from_db()
        self.assertEqual(self.priced_page.price, Decimal("4.50"))

    def test_ac1_unset_price_is_none(self):
        self.null_page.refresh_from_db()
        self.assertIsNone(self.null_page.price)

    def test_ac4_negative_price_fails_full_clean(self):
        page = BreadPage.objects.get(pk=self.priced_page.pk)
        page.price = Decimal("-1")
        with self.assertRaises(ValidationError) as ctx:
            page.full_clean()
        self.assertIn("price", ctx.exception.message_dict)

    def test_ac4_zero_price_is_valid(self):
        field = BreadPage._meta.get_field("price")
        self.assertEqual(field.clean(Decimal("0.00"), None), Decimal("0.00"))

    def test_ac4_smallest_negative_price_is_rejected(self):
        field = BreadPage._meta.get_field("price")
        with self.assertRaises(ValidationError):
            field.clean(Decimal("-0.01"), None)


class PriceEditorTest(PriceTestBase):
    def test_ac1_field_panel_in_content_panels(self):
        names = [
            p.field_name for p in BreadPage.content_panels if isinstance(p, FieldPanel)
        ]
        self.assertIn("price", names)

    def test_ac1_form_class_contains_optional_price_field(self):
        form_class = BreadPage.get_edit_handler().get_form_class()
        self.assertIn("price", form_class.base_fields)
        self.assertFalse(form_class.base_fields["price"].required)

    def test_ac1_create_with_price_stores_value(self):
        response = self.client.post(
            self._add_url(), self._form_data("posted-priced", price="4.50")
        )
        self.assertEqual(response.status_code, 302)
        page = BreadPage.objects.get(slug="posted-priced")
        self.assertEqual(page.price, Decimal("4.50"))

    def test_ac1_create_without_price_stores_null(self):
        response = self.client.post(
            self._add_url(), self._form_data("posted-unpriced", price="")
        )
        self.assertEqual(response.status_code, 302)
        self.assertIsNone(BreadPage.objects.get(slug="posted-unpriced").price)

    def test_ac1_edit_and_publish_updates_price(self):
        url = reverse("wagtailadmin_pages:edit", args=(self.priced_page.id,))
        data = self._form_data("priced-loaf", price="7.25")
        data["title"] = "Priced loaf"
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 302)
        self.priced_page.refresh_from_db()
        self.assertEqual(self.priced_page.price, Decimal("7.25"))

    def test_ac1_boundary_zero_and_max_are_accepted(self):
        for slug, value in (("price-zero", "0.00"), ("price-max", "9999.99")):
            with self.subTest(value=value):
                response = self.client.post(
                    self._add_url(), self._form_data(slug, price=value)
                )
                self.assertEqual(response.status_code, 302)
                self.assertEqual(BreadPage.objects.get(slug=slug).price, Decimal(value))

    def test_ac4_negative_price_is_rejected_and_nothing_stored(self):
        response = self.client.post(
            self._add_url(), self._form_data("posted-negative", price="-1")
        )
        self.assertEqual(response.status_code, 200)
        errors = response.context["form"].errors
        self.assertIn("price", errors)
        self.assertIn(
            "Ensure this value is greater than or equal to 0.00.", errors["price"]
        )
        self.assertFalse(BreadPage.objects.filter(slug="posted-negative").exists())

    def test_ac4_negative_price_on_edit_keeps_existing_price(self):
        url = reverse("wagtailadmin_pages:edit", args=(self.priced_page.id,))
        data = self._form_data("priced-loaf", price="-3")
        data["title"] = "Priced loaf"
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 200)
        self.assertIn("price", response.context["form"].errors)
        self.priced_page.refresh_from_db()
        self.assertEqual(self.priced_page.price, Decimal("4.50"))

    def test_non_numeric_price_is_rejected(self):
        response = self.client.post(
            self._add_url(), self._form_data("posted-text", price="abc")
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("Enter a number.", response.context["form"].errors["price"])
        self.assertFalse(BreadPage.objects.filter(slug="posted-text").exists())

    def test_too_many_decimals_is_rejected(self):
        response = self.client.post(
            self._add_url(), self._form_data("posted-decimals", price="4.505")
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("price", response.context["form"].errors)
        self.assertFalse(BreadPage.objects.filter(slug="posted-decimals").exists())

    def test_too_many_integer_digits_is_rejected(self):
        response = self.client.post(
            self._add_url(), self._form_data("posted-big", price="10000.00")
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("price", response.context["form"].errors)
        self.assertFalse(BreadPage.objects.filter(slug="posted-big").exists())


class PriceDetailPageTest(PriceTestBase):
    def test_ac1_detail_page_shows_label_and_price_in_meta_block(self):
        response = self.client.get(self.priced_page.url)
        self.assertEqual(response.status_code, 200)
        text = page_text(response)
        self.assertIn("Price", text)
        self.assertIn("€4.50", text)
        self.assertGreater(text.index("€4.50"), text.index("bread-detail__meta"))

    def test_ac1_detail_page_hides_price_when_null(self):
        response = self.client.get(self.null_page.url)
        self.assertEqual(response.status_code, 200)
        text = page_text(response)
        self.assertNotIn("Price", text)
        self.assertNotIn("€", text)

    def test_ac1_zero_price_is_shown(self):
        page = self._make_bread("Zero loaf", "zero-loaf", price=Decimal("0.00"))
        response = self.client.get(page.url)
        self.assertIn("€0.00", page_text(response))

    def test_origin_type_ingredients_still_render_with_price(self):
        country = Country.objects.create(title="Narnia")
        bread_type = BreadType.objects.create(title="Sourdoughish")
        ingredient = BreadIngredient.objects.create(name="Moonflour")
        page = self._make_bread(
            "Full meta", "full-meta", origin=country, price=Decimal("12.30")
        )
        page.bread_type = bread_type
        page.ingredients.set([ingredient])
        page.save_revision().publish()
        response = self.client.get(page.url)
        self.assertEqual(response.status_code, 200)
        for text in ("Origin", "Narnia", "Type", "Sourdoughish", "Ingredients"):
            self.assertContains(response, text)
        self.assertContains(response, "Moonflour")
        self.assertIn("€12.30", page_text(response))


class PriceListingTest(PriceTestBase):
    def test_ac5_breads_index_card_shows_price(self):
        response = self.client.get(self.index.url)
        self.assertEqual(response.status_code, 200)
        text = page_text(response)
        self.assertIn('<p class="listing-card__price">€4.50</p>', text)

    def test_ac5_card_without_price_shows_no_price_element(self):
        response = self.client.get(self.index.url)
        text = page_text(response)
        self.assertIn("Free loaf", text)
        # Only the priced bread renders a price element.
        self.assertEqual(text.count("listing-card__price"), 1)

    def test_ac5_each_priced_card_shows_its_own_price(self):
        self._make_bread("Second loaf", "second-loaf", price=Decimal("9.99"))
        text = page_text(self.client.get(self.index.url))
        self.assertIn("€4.50", text)
        self.assertIn("€9.99", text)
        self.assertEqual(text.count("listing-card__price"), 2)

    def test_ac5_card_hides_price_without_show_price_flag(self):
        rendered = render_to_string(
            "includes/card/listing-card.html", {"page": self.priced_page}
        )
        self.assertNotIn("listing-card__price", rendered)
        self.assertNotIn("4.50", rendered)

    def test_ac5_card_shows_price_with_show_price_flag(self):
        rendered = render_to_string(
            "includes/card/listing-card.html",
            {"page": self.priced_page, "show_price": True},
        )
        self.assertIn("listing-card__price", rendered)
        self.assertIn("4.50", html.unescape(rendered))

    def test_ac5_card_with_flag_but_null_price_shows_nothing(self):
        rendered = render_to_string(
            "includes/card/listing-card.html",
            {"page": self.null_page, "show_price": True},
        )
        self.assertNotIn("listing-card__price", rendered)

    def test_ac5_other_index_page_using_listing_card_shows_no_price(self):
        # Regression: pages sharing listing-card.html must not show a price.
        # The home page includes it without show_price.
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertNotIn("listing-card__price", response.content.decode())


class PriceApiTest(PriceTestBase):
    def test_ac1_api_detail_includes_price_string(self):
        response = self.client.get(f"/api/v2/pages/{self.priced_page.id}/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["price"], "4.50")

    def test_ac1_api_detail_includes_null_price(self):
        response = self.client.get(f"/api/v2/pages/{self.null_page.id}/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("price", response.json())
        self.assertIsNone(response.json()["price"])


class PriceMigrationTest(PriceTestBase):
    def _module(self):
        return importlib.import_module(MIGRATION_0014)

    def _price_of(self, page):
        return BreadPage.objects.get(pk=page.pk).price

    def test_ac2_null_prices_get_random_price_in_range_with_two_decimals(self):
        pages = [self._make_bread(f"Null {i}", f"null-bread-{i}") for i in range(15)]
        self._module().set_prices(django_apps, None)
        for page in pages:
            price = self._price_of(page)
            self.assertIsNotNone(price)
            self.assertGreaterEqual(price, Decimal("2.00"))
            self.assertLessEqual(price, Decimal("15.00"))
            self.assertEqual(price, price.quantize(Decimal("0.01")))

    def test_ac2_pre_existing_null_pages_are_all_filled(self):
        self._module().set_prices(django_apps, None)
        self.assertFalse(BreadPage.objects.filter(price__isnull=True).exists())

    def test_ac2_runs_without_error_when_no_pages_exist(self):
        BreadPage.objects.all().delete()
        self._module().set_prices(django_apps, None)
        self.assertEqual(BreadPage.objects.count(), 0)

    def test_ac3_admin_set_price_is_not_overwritten_by_reruns(self):
        page = self._make_bread("Admin set", "admin-set", price=Decimal("9.99"))
        module = self._module()
        module.set_prices(django_apps, None)
        module.set_prices(django_apps, None)
        self.assertEqual(self._price_of(page), Decimal("9.99"))

    def test_ac3_rerun_leaves_already_generated_prices_unchanged(self):
        page = self._make_bread("Gen once", "gen-once")
        module = self._module()
        module.set_prices(django_apps, None)
        first = self._price_of(page)
        module.set_prices(django_apps, None)
        self.assertEqual(self._price_of(page), first)

    def test_ac3_reverse_is_noop_and_keeps_price(self):
        module = self._module()
        operation = module.Migration.operations[0]
        self.assertIs(operation.reverse_code, migrations.RunPython.noop)
        page = self._make_bread("Reverse me", "reverse-me", price=Decimal("9.99"))
        operation.reverse_code(django_apps, None)
        self.assertEqual(self._price_of(page), Decimal("9.99"))

    def test_makemigrations_check_reports_no_changes(self):
        out = StringIO()
        try:
            call_command(
                "makemigrations", "--check", "--dry-run", stdout=out, stderr=out
            )
        except SystemExit:
            self.fail(f"Model changes detected: {out.getvalue()}")

    def test_schema_migration_0013_adds_nullable_price_after_0012(self):
        loader = MigrationLoader(connection)
        key = ("breads", "0013_breadpage_price")
        self.assertIn(key, loader.disk_migrations)
        migration = loader.disk_migrations[key]
        self.assertIn(("breads", "0012_breadpage_gluten_free"), migration.dependencies)
        op = migration.operations[0]
        self.assertEqual(op.model_name, "breadpage")
        self.assertEqual(op.name, "price")
        self.assertTrue(op.field.null)

    def test_data_migration_0014_follows_0013_and_is_latest_leaf(self):
        loader = MigrationLoader(connection)
        key = ("breads", "0014_set_demo_bread_prices")
        migration = loader.disk_migrations[key]
        self.assertIn(("breads", "0013_breadpage_price"), migration.dependencies)
        leaves = [n for n in loader.graph.leaf_nodes() if n[0] == "breads"]
        self.assertEqual(leaves, [key])


class PriceFixtureTest(WagtailPageTestCase):
    def test_ac2_demo_fixture_bread_pages_all_carry_valid_price(self):
        path = (
            Path(bakerydemo.__file__).parent / "base" / "fixtures" / "bakerydemo.json"
        )
        entries = [
            e
            for e in json.loads(path.read_text(encoding="utf-8"))
            if e.get("model") == "breads.breadpage"
        ]
        self.assertGreater(len(entries), 0)
        for entry in entries:
            price = Decimal(str(entry["fields"]["price"]))
            self.assertGreaterEqual(price, Decimal("2.00"))
            self.assertLessEqual(price, Decimal("15.00"))
            self.assertEqual(price, price.quantize(Decimal("0.01")))
