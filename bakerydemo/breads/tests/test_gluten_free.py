from django.contrib.auth.models import User
from django.core.management import call_command
from django.db import connection
from django.db.migrations.executor import MigrationExecutor
from django.test import TransactionTestCase
from django.urls import reverse
from wagtail.models import Page, Site
from wagtail.test.utils import WagtailPageTestCase
from wagtail.test.utils.form_data import nested_form_data, streamfield

from bakerydemo.breads.models import BreadPage, BreadsIndexPage


class GlutenFreeTest(WagtailPageTestCase):
    @classmethod
    def setUpTestData(cls):
        cls.root = Page.get_first_root_node()
        cls.site = Site.objects.create(
            hostname="testserver",
            root_page=cls.root,
            is_default_site=True,
        )
        cls.index = BreadsIndexPage(title="Breads", slug="breads-test")
        cls.root.add_child(instance=cls.index)
        cls.index.save_revision().publish()

    def setUp(self):
        super().setUp()
        User.objects.create_superuser(
            username="testadmin", email="test@example.com", password="password"
        )
        self.client.login(username="testadmin", password="password")

    def make_bread(self, slug, gluten_free=False):
        page = BreadPage(title=slug.title(), slug=slug, gluten_free=gluten_free)
        self.index.add_child(instance=page)
        page.save_revision().publish()
        return page

    def form_data(self, title, slug, **extra):
        data = {"title": title, "slug": slug, "body": streamfield([])}
        data.update(extra)
        return nested_form_data(data)

    def test_ac1_model_default_is_false(self):
        page = BreadPage(title="Plain", slug="plain")
        self.index.add_child(instance=page)
        page.refresh_from_db()
        self.assertIs(page.gluten_free, False)

    def test_ac1_add_view_without_field_saves_false(self):
        url = reverse(
            "wagtailadmin_pages:add", args=("breads", "breadpage", self.index.pk)
        )
        response = self.client.post(url, self.form_data("Added", "added"))
        self.assertEqual(response.status_code, 302)
        page = BreadPage.objects.get(slug="added")
        self.assertIs(page.gluten_free, False)

    def test_ac2_edit_form_contains_gluten_free_field(self):
        page = self.make_bread("edit-form")
        response = self.client.get(reverse("wagtailadmin_pages:edit", args=[page.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'name="gluten_free"')

    def test_ac2_edit_and_publish_with_checkbox_sets_true(self):
        page = self.make_bread("tick")
        data = self.form_data(
            "Tick", "tick", gluten_free="on", **{"action-publish": "action-publish"}
        )
        response = self.client.post(
            reverse("wagtailadmin_pages:edit", args=[page.pk]), data
        )
        self.assertEqual(response.status_code, 302)
        page.refresh_from_db()
        self.assertIs(page.gluten_free, True)

    def test_ac2_edit_and_publish_without_checkbox_sets_false(self):
        page = self.make_bread("untick", gluten_free=True)
        data = self.form_data(
            "Untick", "untick", **{"action-publish": "action-publish"}
        )
        self.client.post(reverse("wagtailadmin_pages:edit", args=[page.pk]), data)
        page.refresh_from_db()
        self.assertIs(page.gluten_free, False)

    def test_ac3_detail_page_shows_label_when_true(self):
        page = self.make_bread("gf-yes", gluten_free=True)
        response = self.client.get(page.url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Gluten free")

    def test_ac4_detail_page_hides_label_when_false(self):
        page = self.make_bread("gf-no", gluten_free=False)
        response = self.client.get(page.url)
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, "Gluten free")

    def test_ac5_api_detail_returns_true(self):
        page = self.make_bread("api-yes", gluten_free=True)
        response = self.client.get(reverse("wagtailapi:pages:detail", args=[page.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertIs(response.json()["gluten_free"], True)

    def test_ac5_api_detail_returns_false_by_default(self):
        page = self.make_bread("api-no")
        response = self.client.get(reverse("wagtailapi:pages:detail", args=[page.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertIs(response.json()["gluten_free"], False)

    def test_ac5_api_listing_exposes_field_on_request(self):
        self.make_bread("api-list", gluten_free=True)
        response = self.client.get(
            reverse("wagtailapi:pages:listing"),
            {"type": "breads.BreadPage", "fields": "gluten_free"},
        )
        self.assertEqual(response.status_code, 200)
        items = response.json()["items"]
        self.assertEqual(len(items), 1)
        self.assertIs(items[0]["gluten_free"], True)

    def test_ac5_api_unknown_page_returns_404(self):
        response = self.client.get(reverse("wagtailapi:pages:detail", args=[999999]))
        self.assertEqual(response.status_code, 404)

    def test_ac7_makemigrations_check_detects_no_changes(self):
        try:
            call_command("makemigrations", "--check", "--dry-run", verbosity=0)
        except SystemExit:
            self.fail("makemigrations --check detected pending model changes")


class GlutenFreeMigrationTest(TransactionTestCase):
    migrate_from = [("breads", "0011_alter_breadpage_body")]
    migrate_to = [("breads", "0012_breadpage_gluten_free")]

    def tearDown(self):
        executor = MigrationExecutor(connection)
        executor.loader.build_graph()
        executor.migrate(executor.loader.graph.leaf_nodes())
        super().tearDown()

    def test_ac6_existing_rows_get_false_after_migration(self):
        executor = MigrationExecutor(connection)
        executor.migrate(self.migrate_from)
        old_apps = executor.loader.project_state(self.migrate_from).apps

        ContentType = old_apps.get_model("contenttypes", "ContentType")
        Locale = old_apps.get_model("wagtailcore", "Locale")
        OldBread = old_apps.get_model("breads", "BreadPage")
        ct, _ = ContentType.objects.get_or_create(app_label="breads", model="breadpage")
        locale, _ = Locale.objects.get_or_create(language_code="en")
        old = OldBread.objects.create(
            title="Old",
            slug="old",
            path="00019999",
            depth=2,
            content_type=ct,
            locale=locale,
        )
        self.assertFalse(hasattr(old, "gluten_free"))

        executor = MigrationExecutor(connection)
        executor.loader.build_graph()
        executor.migrate(self.migrate_to)
        new_apps = executor.loader.project_state(self.migrate_to).apps
        NewBread = new_apps.get_model("breads", "BreadPage")
        self.assertIs(NewBread.objects.get(pk=old.pk).gluten_free, False)
