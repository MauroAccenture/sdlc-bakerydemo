from django.contrib.auth.models import User
from django.core.management import call_command
from django.db.migrations.loader import MigrationLoader
from django.urls import reverse
from wagtail.models import Page, Site
from wagtail.test.utils import WagtailPageTestCase
from wagtail.test.utils.form_data import nested_form_data, streamfield

from bakerydemo.breads.models import (
    BreadPage,
    BreadsIndexPage,
    BreadType,
    Country,
)


class GlutenFreeTest(WagtailPageTestCase):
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

    def setUp(self):
        super().setUp()
        User.objects.create_superuser(
            username="testadmin", email="test@example.com", password="password"
        )
        self.client.login(username="testadmin", password="password")

    def make_bread(self, slug, **kwargs):
        bread = BreadPage(title=slug.title(), slug=slug, **kwargs)
        self.index.add_child(instance=bread)
        bread.save_revision().publish()
        return bread

    def form_data(self, slug, **extra):
        data = {
            "title": slug.title(),
            "slug": slug,
            "introduction": "",
            "body": streamfield([]),
            "action-publish": "Publish",
        }
        data.update(extra)
        return nested_form_data(data)

    def add_url(self):
        return reverse(
            "wagtailadmin_pages:add", args=("breads", "breadpage", self.index.id)
        )

    # AC-1
    def test_ac1_new_bread_page_defaults_gluten_free_false(self):
        bread = self.make_bread("default-bread")
        bread.refresh_from_db()
        self.assertIs(bread.gluten_free, False)

    # AC-1
    def test_ac1_add_form_has_gluten_free_field_labelled(self):
        response = self.client.get(self.add_url())
        self.assertEqual(response.status_code, 200)
        field = response.context["form"].fields["gluten_free"]
        self.assertEqual(field.label, "Gluten free")

    # AC-1
    def test_ac1_post_without_checkbox_saves_false(self):
        response = self.client.post(self.add_url(), self.form_data("no-checkbox"))
        self.assertEqual(response.status_code, 302)
        page = BreadPage.objects.get(slug="no-checkbox")
        self.assertIs(page.gluten_free, False)

    # AC-2
    def test_ac2_post_with_checkbox_and_publish_saves_true(self):
        response = self.client.post(
            self.add_url(), self.form_data("ticked", gluten_free="on")
        )
        self.assertEqual(response.status_code, 302)
        page = BreadPage.objects.get(slug="ticked")
        self.assertIs(page.gluten_free, True)
        self.assertTrue(page.live)

    # AC-2
    def test_ac2_edit_form_tick_and_publish_sets_true(self):
        bread = self.make_bread("edit-me")
        url = reverse("wagtailadmin_pages:edit", args=(bread.id,))
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertIn("gluten_free", response.context["form"].fields)
        response = self.client.post(url, self.form_data("edit-me", gluten_free="on"))
        self.assertEqual(response.status_code, 302)
        bread.refresh_from_db()
        self.assertIs(bread.gluten_free, True)

    # AC-3
    def test_ac3_detail_page_shows_label_when_true(self):
        bread = self.make_bread("gf-yes", gluten_free=True)
        response = self.client.get(bread.url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Gluten free")

    # AC-4
    def test_ac4_detail_page_hides_label_when_false(self):
        bread = self.make_bread("gf-no", gluten_free=False)
        response = self.client.get(bread.url)
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, "Gluten free")

    # AC-5
    def test_ac5_api_detail_returns_true(self):
        bread = self.make_bread("api-yes", gluten_free=True)
        response = self.client.get(f"/api/v2/pages/{bread.id}/")
        self.assertEqual(response.status_code, 200)
        self.assertIs(response.json()["gluten_free"], True)

    # AC-5
    def test_ac5_api_detail_returns_false_for_default(self):
        bread = self.make_bread("api-no")
        response = self.client.get(f"/api/v2/pages/{bread.id}/")
        self.assertEqual(response.status_code, 200)
        self.assertIs(response.json()["gluten_free"], False)

    # AC-5
    def test_ac5_api_listing_accepts_gluten_free_field(self):
        self.make_bread("api-list", gluten_free=True)
        response = self.client.get(
            "/api/v2/pages/?type=breads.BreadPage&fields=gluten_free"
        )
        self.assertEqual(response.status_code, 200)
        items = response.json()["items"]
        self.assertTrue(items)
        self.assertTrue(all("gluten_free" in item for item in items))

    # AC-5
    def test_ac5_api_is_read_only(self):
        bread = self.make_bread("api-ro")
        response = self.client.post(f"/api/v2/pages/{bread.id}/", {"gluten_free": True})
        self.assertIn(response.status_code, (403, 405))
        bread.refresh_from_db()
        self.assertIs(bread.gluten_free, False)

    # AC-6
    def test_ac6_migration_adds_field_with_false_default(self):
        self.assertIs(BreadPage._meta.get_field("gluten_free").default, False)
        loader = MigrationLoader(None)
        state = loader.project_state(("breads", "0012_breadpage_gluten_free"))
        field = state.models["breads", "breadpage"].fields["gluten_free"]
        self.assertIs(field.default, False)

    # AC-6
    def test_ac6_migration_is_additive_and_depends_on_0011(self):
        loader = MigrationLoader(None)
        migration = loader.disk_migrations[("breads", "0012_breadpage_gluten_free")]
        self.assertIn(("breads", "0011_alter_breadpage_body"), migration.dependencies)
        self.assertEqual(len(migration.operations), 1)
        operation = migration.operations[0]
        self.assertEqual(operation.model_name, "breadpage")
        self.assertEqual(operation.name, "gluten_free")
        self.assertIs(operation.field.default, False)

    # AC-3, AC-4
    def test_ac3_label_sits_alongside_other_metadata(self):
        country = Country.objects.create(title="Testland")
        bread_type = BreadType.objects.create(title="Testloaf")
        bread = self.make_bread(
            "gf-meta", gluten_free=True, origin=country, bread_type=bread_type
        )
        response = self.client.get(bread.url)
        self.assertContains(response, "Origin")
        self.assertContains(response, "Testland")
        self.assertContains(response, "Testloaf")
        self.assertContains(response, "Gluten free")

    # AC-4
    def test_ac4_other_metadata_still_renders_without_label(self):
        country = Country.objects.create(title="Testland")
        bread = self.make_bread("gf-meta-no", origin=country)
        response = self.client.get(bread.url)
        self.assertContains(response, "Testland")
        self.assertNotContains(response, "Gluten free")

    # AC-7
    def test_ac7_makemigrations_check_detects_no_changes(self):
        try:
            call_command("makemigrations", "--check", "--dry-run", verbosity=0)
        except SystemExit as exc:
            self.fail(f"makemigrations --check detected changes: {exc}")
