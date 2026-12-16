from django.contrib.auth import get_user_model
from django.db.migrations.loader import MigrationLoader
from django.test import TestCase
from django.urls import reverse
from wagtail.models import Page, Site
from wagtail.test.utils import WagtailPageTestCase
from wagtail.test.utils.form_data import inline_formset, nested_form_data, streamfield

from bakerydemo.breads.models import (
    BreadIngredient,
    BreadPage,
    BreadsIndexPage,
    BreadType,
    Country,
)


def make_tree():
    root = Page.get_first_root_node()
    Site.objects.all().delete()
    Site.objects.create(
        hostname="testserver",
        port=80,
        site_name="Bakery",
        root_page=root,
        is_default_site=True,
    )
    index = BreadsIndexPage(title="Breads", slug="gf-breads")
    root.add_child(instance=index)
    return index


def make_bread(index, slug, **kwargs):
    bread = BreadPage(title=slug.title(), slug=slug, **kwargs)
    index.add_child(instance=bread)
    bread.save_revision().publish()
    return BreadPage.objects.get(pk=bread.pk)


class GlutenFreeAdminTest(WagtailPageTestCase):
    def setUp(self):
        self.index = make_tree()
        self.bread = make_bread(self.index, "admin-loaf")
        self.user = get_user_model().objects.create_superuser(
            username="gf-admin", email="gf@example.com", password="pw"
        )
        self.client.force_login(self.user)

    def test_ac1_form_class_has_gluten_free_field(self):
        form_class = BreadPage.get_edit_handler().get_form_class()
        self.assertIn("gluten_free", form_class.base_fields)

    def test_ac1_admin_edit_view_shows_checkbox(self):
        response = self.client.get(
            reverse("wagtailadmin_pages:edit", args=[self.bread.pk])
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'name="gluten_free"')

    def _post(self, checked):
        data = {
            "title": self.bread.title,
            "slug": self.bread.slug,
            "introduction": "",
            "body": streamfield([]),
            "comments": inline_formset([]),
            "action-publish": "Publish",
        }
        if checked:
            data["gluten_free"] = "on"
        return self.client.post(
            reverse("wagtailadmin_pages:edit", args=[self.bread.pk]),
            nested_form_data(data),
        )

    def test_ac1_posting_checked_saves_true(self):
        response = self._post(True)
        self.assertEqual(response.status_code, 302)
        self.assertTrue(BreadPage.objects.get(pk=self.bread.pk).gluten_free)

    def test_ac1_posting_unchecked_saves_false(self):
        BreadPage.objects.filter(pk=self.bread.pk).update(gluten_free=True)
        response = self._post(False)
        self.assertEqual(response.status_code, 302)
        self.assertFalse(BreadPage.objects.get(pk=self.bread.pk).gluten_free)


class GlutenFreeDetailPageTest(TestCase):
    def setUp(self):
        self.index = make_tree()

    def test_ac2_detail_page_shows_gluten_free_when_true(self):
        bread = make_bread(self.index, "gf-loaf", gluten_free=True)
        response = self.client.get(bread.url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Gluten free")
        self.assertContains(response, "Dietary")

    def test_ac3_detail_page_hides_gluten_free_when_false(self):
        bread = make_bread(self.index, "plain-loaf", gluten_free=False)
        response = self.client.get(bread.url)
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, "Gluten free")
        self.assertNotContains(response, "Dietary")

    def test_ac3_detail_page_hides_gluten_free_by_default(self):
        bread = make_bread(self.index, "default-loaf")
        response = self.client.get(bread.url)
        self.assertNotContains(response, "Gluten free")


class GlutenFreeApiTest(TestCase):
    def setUp(self):
        self.index = make_tree()
        self.gf = make_bread(self.index, "api-gf", gluten_free=True)
        self.plain = make_bread(self.index, "api-plain")

    def test_ac4_api_detail_true(self):
        response = self.client.get(f"/api/v2/pages/{self.gf.pk}/")
        self.assertEqual(response.status_code, 200)
        self.assertIs(response.json()["gluten_free"], True)

    def test_ac4_api_detail_default_false(self):
        response = self.client.get(f"/api/v2/pages/{self.plain.pk}/")
        self.assertEqual(response.status_code, 200)
        self.assertIs(response.json()["gluten_free"], False)

    def test_ac4_api_listing_with_fields_param(self):
        response = self.client.get(
            "/api/v2/pages/?type=breads.BreadPage&fields=gluten_free"
        )
        self.assertEqual(response.status_code, 200)
        items = {i["title"]: i["gluten_free"] for i in response.json()["items"]}
        self.assertIs(items[self.gf.title], True)
        self.assertIs(items[self.plain.title], False)


class GlutenFreeDefaultAndMigrationTest(TestCase):
    def test_ac5_new_page_defaults_to_false(self):
        index = make_tree()
        bread = make_bread(index, "unset-loaf")
        self.assertIs(bread.gluten_free, False)

    def test_ac5_model_field_default_is_false(self):
        field = BreadPage._meta.get_field("gluten_free")
        self.assertIs(field.default, False)

    def test_ac5_migration_is_single_add_field_with_false_default(self):
        loader = MigrationLoader(None, ignore_no_migrations=True)
        migration = loader.disk_migrations[("breads", "0012_breadpage_gluten_free")]
        self.assertEqual(
            migration.dependencies, [("breads", "0011_alter_breadpage_body")]
        )
        self.assertEqual(len(migration.operations), 1)
        op = migration.operations[0]
        self.assertEqual(type(op).__name__, "AddField")
        self.assertEqual(op.model_name, "breadpage")
        self.assertEqual(op.name, "gluten_free")
        self.assertIs(op.field.default, False)


class GlutenFreeMetaBlockRegressionTest(TestCase):
    def test_origin_type_ingredients_still_render_with_gluten_free(self):
        index = make_tree()
        country = Country.objects.create(title="Narnia")
        bread_type = BreadType.objects.create(title="Sourdough")
        ingredient = BreadIngredient.objects.create(name="Rye flour")
        bread = make_bread(
            index,
            "meta-loaf",
            gluten_free=True,
            origin=country,
            bread_type=bread_type,
        )
        bread.ingredients.add(ingredient)
        bread.save()
        response = self.client.get(bread.url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Origin")
        self.assertContains(response, "Narnia")
        self.assertContains(response, "Type")
        self.assertContains(response, "Sourdough")
        self.assertContains(response, "Ingredients")
        self.assertContains(response, "Rye flour")
        self.assertContains(response, "Gluten free")
