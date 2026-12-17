from django import forms
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.db.migrations.loader import MigrationLoader
from django.test import TestCase
from django.urls import reverse
from wagtail.models import Site

from bakerydemo.breads.models import (
    BreadIngredient,
    BreadPage,
    BreadsIndexPage,
    BreadType,
    Country,
)

LABEL = "Gluten free"


class GlutenFreeTests(TestCase):
    def setUp(self):
        root = Site.objects.get(is_default_site=True).root_page
        self.index = root.add_child(
            instance=BreadsIndexPage(title="Breads", slug="breads-gf")
        )
        self.gf_page = self.index.add_child(
            instance=BreadPage(title="Rye", slug="rye", gluten_free=True)
        )
        self.plain_page = self.index.add_child(
            instance=BreadPage(title="Wheat", slug="wheat", gluten_free=False)
        )

    def _login(self):
        user = get_user_model().objects.create_superuser(
            username="gf-admin", email="gf@example.com", password="pw"
        )
        self.client.force_login(user)

    # AC-1
    def test_ac1_model_field_defaults_to_false(self):
        field = BreadPage._meta.get_field("gluten_free")
        self.assertIs(field.default, False)

    def test_ac1_edit_form_has_unchecked_checkbox(self):
        self._login()
        response = self.client.get(
            reverse("wagtailadmin_pages:edit", args=[self.plain_page.id])
        )
        self.assertEqual(response.status_code, 200)
        form = response.context["form"]
        self.assertIn("gluten_free", form.fields)
        self.assertIsInstance(form.fields["gluten_free"], forms.BooleanField)
        self.assertIsInstance(form.fields["gluten_free"].widget, forms.CheckboxInput)
        self.assertFalse(form["gluten_free"].value())

    def test_ac1_edit_form_checkbox_checked_when_page_is_gluten_free(self):
        self._login()
        response = self.client.get(
            reverse("wagtailadmin_pages:edit", args=[self.gf_page.id])
        )
        self.assertTrue(response.context["form"]["gluten_free"].value())

    def test_ac1_add_form_checkbox_unchecked_by_default(self):
        self._login()
        response = self.client.get(
            reverse(
                "wagtailadmin_pages:add",
                args=["breads", "breadpage", self.index.id],
            )
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.context["form"]["gluten_free"].value())

    # AC-2
    def test_ac2_detail_page_shows_label_when_gluten_free(self):
        response = self.client.get(self.gf_page.url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, LABEL)

    # AC-3
    def test_ac3_detail_page_hides_label_when_not_gluten_free(self):
        response = self.client.get(self.plain_page.url)
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, LABEL)

    # AC-4
    def test_ac4_api_detail_returns_true(self):
        response = self.client.get(f"/api/v2/pages/{self.gf_page.id}/")
        self.assertEqual(response.status_code, 200)
        self.assertIs(response.json()["gluten_free"], True)

    # AC-5
    def test_ac5_api_detail_returns_false(self):
        response = self.client.get(f"/api/v2/pages/{self.plain_page.id}/")
        self.assertEqual(response.status_code, 200)
        self.assertIs(response.json()["gluten_free"], False)

    def test_api_list_includes_gluten_free_field(self):
        response = self.client.get(
            "/api/v2/pages/?type=breads.BreadPage&fields=gluten_free"
        )
        self.assertEqual(response.status_code, 200)
        items = {i["id"]: i["gluten_free"] for i in response.json()["items"]}
        self.assertIs(items[self.gf_page.id], True)
        self.assertIs(items[self.plain_page.id], False)

    def test_api_unpublished_page_returns_404(self):
        self.gf_page.unpublish()
        response = self.client.get(f"/api/v2/pages/{self.gf_page.id}/")
        self.assertEqual(response.status_code, 404)

    # AC-6
    def test_ac6_page_created_without_value_is_false_and_renders(self):
        page = self.index.add_child(instance=BreadPage(title="Old", slug="old"))
        page.refresh_from_db()
        self.assertIs(page.gluten_free, False)
        response = self.client.get(page.url)
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, LABEL)

    def test_ac6_no_pending_model_changes(self):
        # Raises SystemExit if the models and migrations are out of sync.
        call_command("makemigrations", check=True, dry_run=True, verbosity=0)

    def test_ac6_migration_0012_depends_on_0011(self):
        loader = MigrationLoader(None, ignore_no_migrations=True)
        migration = loader.disk_migrations[("breads", "0012_breadpage_gluten_free")]
        self.assertIn(("breads", "0011_alter_breadpage_body"), migration.dependencies)


class BreadDetailMetaRenderingTests(TestCase):
    """Existing meta blocks still render alongside the new label."""

    def test_origin_type_ingredients_and_label_render_together(self):
        root = Site.objects.get(is_default_site=True).root_page
        index = root.add_child(instance=BreadsIndexPage(title="B", slug="b-meta"))
        country = Country.objects.create(title="Atlantis")
        bread_type = BreadType.objects.create(title="Sourdoughish")
        ingredient = BreadIngredient.objects.create(name="Moonflour")
        page = index.add_child(
            instance=BreadPage(
                title="Meta",
                slug="meta",
                origin=country,
                bread_type=bread_type,
                gluten_free=True,
            )
        )
        page.ingredients.add(ingredient)
        page.save()
        response = self.client.get(page.url)
        self.assertEqual(response.status_code, 200)
        for text in (
            "Origin",
            "Atlantis",
            "Type",
            "Sourdoughish",
            "Ingredients",
            "Moonflour",
            LABEL,
        ):
            self.assertContains(response, text)
