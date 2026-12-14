import os

from django import forms
from django.conf import settings
from django.contrib.auth.models import User
from django.core.management import call_command
from django.db import connection
from django.db.migrations.executor import MigrationExecutor
from django.test import TestCase, TransactionTestCase
from django.urls import reverse
from wagtail.models import Page, Site
from wagtail.test.utils import WagtailPageTestCase
from wagtail.test.utils.form_data import nested_form_data, streamfield

from bakerydemo.breads.models import BreadPage, BreadsIndexPage

LABEL_MARKUP = '<p class="bread-detail__meta-title">Gluten free</p>'


class GlutenFreeTestBase(WagtailPageTestCase):
    @classmethod
    def setUpTestData(cls):
        cls.root = Page.get_first_root_node()
        Site.objects.all().delete()
        cls.site = Site.objects.create(
            hostname="testserver",
            root_page=cls.root,
            is_default_site=True,
        )
        cls.index = BreadsIndexPage(title="Breads", slug="breads-test")
        cls.root.add_child(instance=cls.index)
        cls.index.save_revision().publish()

    def make_bread(self, slug, gluten_free=None, live=True):
        kwargs = {"title": slug.title(), "slug": slug}
        if gluten_free is not None:
            kwargs["gluten_free"] = gluten_free
        page = BreadPage(**kwargs)
        self.index.add_child(instance=page)
        if live:
            page.save_revision().publish()
        return BreadPage.objects.get(pk=page.pk)

    def login(self):
        User.objects.create_superuser(
            username="glutenadmin", email="g@example.com", password="password"
        )
        self.client.login(username="glutenadmin", password="password")


class GlutenFreeModelAndFormTest(GlutenFreeTestBase):
    def test_ac1_new_bread_page_defaults_to_false(self):
        page = self.make_bread("default-bread")
        self.assertFalse(page.gluten_free)

    def test_ac1_admin_add_form_without_field_stores_false(self):
        self.login()
        data = nested_form_data(
            {
                "title": "Added bread",
                "slug": "added-bread",
                "body": streamfield([]),
            }
        )
        self.assertCanCreate(self.index, BreadPage, data)
        page = BreadPage.objects.get(slug="added-bread")
        self.assertFalse(page.gluten_free)

    def test_ac2_edit_form_with_gluten_free_and_publish_stores_true(self):
        self.login()
        page = self.make_bread("edit-bread", gluten_free=False)
        data = nested_form_data(
            {
                "title": page.title,
                "slug": page.slug,
                "body": streamfield([]),
                "gluten_free": "on",
                "action-publish": "Publish",
            }
        )
        response = self.client.post(
            reverse("wagtailadmin_pages:edit", args=[page.pk]), data
        )
        self.assertEqual(response.status_code, 302)
        page.refresh_from_db()
        self.assertTrue(page.gluten_free)
        self.assertTrue(page.live)

    def test_edit_form_has_optional_gluten_free_boolean_field(self):
        form_class = BreadPage.get_edit_handler().get_form_class()
        field = form_class.base_fields["gluten_free"]
        self.assertIsInstance(field, forms.BooleanField)
        self.assertFalse(field.required)


class GlutenFreeDisplayTest(GlutenFreeTestBase):
    def test_ac3_detail_page_shows_label_when_true(self):
        page = self.make_bread("gf-true", gluten_free=True)
        response = self.client.get(page.url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, LABEL_MARKUP, html=False)

    def test_ac4_detail_page_hides_label_when_false(self):
        page = self.make_bread("gf-false", gluten_free=False)
        response = self.client.get(page.url)
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, LABEL_MARKUP)
        self.assertNotContains(response, "Gluten free")


class GlutenFreeApiTest(GlutenFreeTestBase):
    def test_ac5_api_detail_returns_true(self):
        page = self.make_bread("api-true", gluten_free=True)
        response = self.client.get(f"/api/v2/pages/{page.pk}/")
        self.assertEqual(response.status_code, 200)
        self.assertIs(response.json()["gluten_free"], True)

    def test_ac5_api_detail_returns_false(self):
        page = self.make_bread("api-false", gluten_free=False)
        response = self.client.get(f"/api/v2/pages/{page.pk}/")
        self.assertEqual(response.status_code, 200)
        self.assertIs(response.json()["gluten_free"], False)

    def test_ac5_api_listing_fields_includes_gluten_free(self):
        self.make_bread("api-list", gluten_free=True)
        response = self.client.get(
            "/api/v2/pages/?type=breads.BreadPage&fields=gluten_free"
        )
        self.assertEqual(response.status_code, 200)
        items = response.json()["items"]
        self.assertTrue(items)
        self.assertIs(items[0]["gluten_free"], True)

    def test_ac5_api_write_methods_not_allowed(self):
        page = self.make_bread("api-write", gluten_free=False)
        url = f"/api/v2/pages/{page.pk}/"
        self.assertEqual(self.client.post(url, {"gluten_free": True}).status_code, 405)
        self.assertEqual(self.client.patch(url, {"gluten_free": True}).status_code, 405)
        page.refresh_from_db()
        self.assertFalse(page.gluten_free)


class GlutenFreeDemoDataTest(TestCase):
    def test_ac6_demo_fixture_loads_and_bread_pages_default_to_false(self):
        fixture_file = os.path.join(
            settings.PROJECT_DIR, "base", "fixtures", "bakerydemo.json"
        )
        # Same clean-up as the load_initial_data command performs before loaddata.
        Site.objects.filter(hostname="localhost").delete()
        Page.objects.filter(title="Welcome to your new Wagtail site!").delete()
        call_command("loaddata", fixture_file, verbosity=0)
        breads = BreadPage.objects.all()
        self.assertTrue(breads.exists())
        self.assertFalse(breads.filter(gluten_free=True).exists())


class GlutenFreeMigrationTest(TransactionTestCase):
    def test_ac6_existing_pages_get_false_after_migration(self):
        try:
            root = Page.get_first_root_node()
        except IndexError:
            root = Page.add_root(title="Root", slug="root")
        index = BreadsIndexPage(title="Breads", slug="breads-mig")
        root.add_child(instance=index)
        bread = BreadPage(title="Old bread", slug="old-bread")
        index.add_child(instance=bread)
        pk = bread.pk

        executor = MigrationExecutor(connection)
        executor.migrate([("breads", "0011_alter_breadpage_body")])
        executor = MigrationExecutor(connection)
        executor.migrate([("breads", "0012_breadpage_gluten_free")])

        self.assertFalse(BreadPage.objects.get(pk=pk).gluten_free)

    def test_ac7_no_further_model_changes_detected(self):
        try:
            call_command("makemigrations", "--check", "--dry-run", verbosity=0)
        except SystemExit:
            self.fail("makemigrations --check detected model changes")
