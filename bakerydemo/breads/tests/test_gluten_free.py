from io import StringIO

from django.contrib.auth.models import User
from django.core.management import call_command
from django.db import connection
from django.db.migrations.loader import MigrationLoader
from django.urls import reverse
from wagtail.admin.panels import FieldPanel
from wagtail.models import Page, Site
from wagtail.test.utils import WagtailPageTestCase
from wagtail.test.utils.form_data import nested_form_data, streamfield

from bakerydemo.breads.models import (
    BreadIngredient,
    BreadPage,
    BreadsIndexPage,
    BreadType,
    Country,
)


class GlutenFreeTestBase(WagtailPageTestCase):
    @classmethod
    def setUpTestData(cls):
        cls.root = Page.get_first_root_node()
        cls.site = Site.objects.create(
            hostname="testserver",
            root_page=cls.root,
            is_default_site=True,
        )
        cls.index = BreadsIndexPage(title="Breads GF", slug="breads-gf-test")
        cls.root.add_child(instance=cls.index)
        cls.index.save_revision().publish()

        cls.gf_page = cls._make_bread("Rye GF", "rye-gf", gluten_free=True)
        cls.plain_page = cls._make_bread("Wheat", "wheat-plain", gluten_free=False)

    @classmethod
    def _make_bread(cls, title, slug, **kwargs):
        page = BreadPage(title=title, slug=slug, **kwargs)
        cls.index.add_child(instance=page)
        page.save_revision().publish()
        return page

    def setUp(self):
        super().setUp()
        User.objects.create_superuser(
            username="gfadmin", email="gf@example.com", password="password"
        )
        self.client.login(username="gfadmin", password="password")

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


class GlutenFreeModelTest(GlutenFreeTestBase):
    def test_ac1_default_is_false_when_not_set(self):
        page = BreadPage(title="Default", slug="default-bread")
        self.index.add_child(instance=page)
        page.refresh_from_db()
        self.assertIs(page.gluten_free, False)

    def test_ac1_field_default_is_false_and_not_nullable(self):
        field = BreadPage._meta.get_field("gluten_free")
        self.assertIs(field.default, False)
        self.assertFalse(field.null)

    def test_ac2_true_value_persists(self):
        self.gf_page.refresh_from_db()
        self.assertIs(self.gf_page.gluten_free, True)


class GlutenFreeEditorTest(GlutenFreeTestBase):
    def test_ac1_field_panel_in_content_panels(self):
        names = [
            p.field_name for p in BreadPage.content_panels if isinstance(p, FieldPanel)
        ]
        self.assertIn("gluten_free", names)

    def test_ac1_form_class_contains_gluten_free_field(self):
        form_class = BreadPage.get_edit_handler().get_form_class()
        self.assertIn("gluten_free", form_class.base_fields)
        self.assertFalse(form_class.base_fields["gluten_free"].required)

    def test_ac1_create_without_ticking_stores_false(self):
        url = reverse(
            "wagtailadmin_pages:add", args=("breads", "breadpage", self.index.id)
        )
        response = self.client.post(url, self._form_data("posted-untouched"))
        self.assertEqual(response.status_code, 302)
        page = BreadPage.objects.get(slug="posted-untouched")
        self.assertIs(page.gluten_free, False)

    def test_ac2_create_with_gluten_free_ticked_stores_true(self):
        url = reverse(
            "wagtailadmin_pages:add", args=("breads", "breadpage", self.index.id)
        )
        response = self.client.post(
            url, self._form_data("posted-ticked", gluten_free="on")
        )
        self.assertEqual(response.status_code, 302)
        page = BreadPage.objects.get(slug="posted-ticked")
        page.refresh_from_db()
        self.assertIs(page.gluten_free, True)

    def test_ac2_edit_and_publish_with_tick_stores_true(self):
        page = self._make_bread("Edit me", "edit-me")
        self.assertIs(page.gluten_free, False)
        url = reverse("wagtailadmin_pages:edit", args=(page.id,))
        data = self._form_data("edit-me", gluten_free="on")
        data["title"] = "Edit me"
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 302)
        page.refresh_from_db()
        self.assertIs(page.gluten_free, True)

    def test_ac2_edit_and_publish_without_tick_stores_false(self):
        page = self._make_bread("Untick me", "untick-me", gluten_free=True)
        url = reverse("wagtailadmin_pages:edit", args=(page.id,))
        data = self._form_data("untick-me")
        data["title"] = "Untick me"
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 302)
        page.refresh_from_db()
        self.assertIs(page.gluten_free, False)


class GlutenFreeDisplayTest(GlutenFreeTestBase):
    def test_ac3_label_shown_inside_meta_block_when_true(self):
        response = self.client.get(self.gf_page.url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Gluten free")
        html = response.content.decode()
        meta_start = html.index("bread-detail__meta")
        self.assertGreater(html.index("Gluten free"), meta_start)

    GF_PATTERN = (
        r'<p class="bread-detail__meta-title">Gluten free</p>\s*'
        r'<p class="bread-detail__meta-content">{value}</p>'
    )

    def test_ac1_title_followed_by_yes_when_true(self):
        response = self.client.get(self.gf_page.url)
        self.assertEqual(response.status_code, 200)
        self.assertRegex(response.content.decode(), self.GF_PATTERN.format(value="Yes"))

    def test_ac2_title_followed_by_false_when_explicit_false(self):
        response = self.client.get(self.plain_page.url)
        self.assertEqual(response.status_code, 200)
        html = response.content.decode()
        self.assertRegex(html, self.GF_PATTERN.format(value="false"))
        self.assertNotRegex(html, self.GF_PATTERN.format(value="Yes"))

    def test_ac3_title_followed_by_false_when_default_not_set(self):
        page = self._make_bread("Default GF", "default-gf")
        response = self.client.get(page.url)
        self.assertEqual(response.status_code, 200)
        self.assertRegex(
            response.content.decode(), self.GF_PATTERN.format(value="false")
        )

    def test_ac4_index_page_does_not_contain_gluten_free_text(self):
        response = self.client.get(self.index.url)
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, "Gluten free")

    def test_ac2_false_block_sits_between_type_and_ingredients(self):
        country = Country.objects.create(title="Narnia")
        bread_type = BreadType.objects.create(title="Sourdoughish")
        ingredient = BreadIngredient.objects.create(name="Moonflour")
        page = self._make_bread(
            "Order check", "order-check", gluten_free=False, origin=country
        )
        page.bread_type = bread_type
        page.ingredients.set([ingredient])
        page.save_revision().publish()
        response = self.client.get(page.url)
        self.assertEqual(response.status_code, 200)
        html = response.content.decode()
        self.assertRegex(html, self.GF_PATTERN.format(value="false"))
        for text in ("Origin", "Narnia", "Type", "Sourdoughish", "Moonflour"):
            self.assertContains(response, text)
        positions = [
            html.index(">Origin<"),
            html.index(">Type<"),
            html.index(">Gluten free<"),
            html.index(">Ingredients<"),
        ]
        self.assertEqual(positions, sorted(positions))

    def test_origin_type_ingredients_still_render(self):
        country = Country.objects.create(title="Narnia")
        bread_type = BreadType.objects.create(title="Sourdoughish")
        ingredient = BreadIngredient.objects.create(name="Moonflour")
        page = self._make_bread(
            "Full meta", "full-meta", gluten_free=True, origin=country
        )
        page.bread_type = bread_type
        page.ingredients.set([ingredient])
        page.save_revision().publish()
        response = self.client.get(page.url)
        self.assertEqual(response.status_code, 200)
        for text in ("Origin", "Narnia", "Type", "Sourdoughish", "Ingredients"):
            self.assertContains(response, text)
        self.assertContains(response, "Gluten free")


class GlutenFreeApiTest(GlutenFreeTestBase):
    def test_ac5_detail_includes_true(self):
        response = self.client.get(f"/api/v2/pages/{self.gf_page.id}/")
        self.assertEqual(response.status_code, 200)
        self.assertIs(response.json()["gluten_free"], True)

    def test_ac5_detail_includes_false(self):
        response = self.client.get(f"/api/v2/pages/{self.plain_page.id}/")
        self.assertEqual(response.status_code, 200)
        self.assertIs(response.json()["gluten_free"], False)

    def test_ac5_list_with_fields_includes_gluten_free(self):
        response = self.client.get(
            "/api/v2/pages/?type=breads.BreadPage&fields=gluten_free"
        )
        self.assertEqual(response.status_code, 200)
        items = {i["id"]: i for i in response.json()["items"]}
        self.assertIs(items[self.gf_page.id]["gluten_free"], True)
        self.assertIs(items[self.plain_page.id]["gluten_free"], False)

    def test_ac5_api_is_read_only(self):
        url = f"/api/v2/pages/{self.gf_page.id}/"
        self.assertEqual(self.client.post(url, {"gluten_free": False}).status_code, 405)
        self.assertEqual(self.client.put(url, {"gluten_free": False}).status_code, 405)
        self.gf_page.refresh_from_db()
        self.assertIs(self.gf_page.gluten_free, True)

    def test_unknown_page_id_returns_404(self):
        response = self.client.get("/api/v2/pages/999999/")
        self.assertEqual(response.status_code, 404)


class GlutenFreeMigrationTest(GlutenFreeTestBase):
    def test_ac7_makemigrations_check_reports_no_changes(self):
        out = StringIO()
        try:
            call_command(
                "makemigrations", "--check", "--dry-run", stdout=out, stderr=out
            )
        except SystemExit:
            self.fail(f"Model changes detected: {out.getvalue()}")

    def test_ac6_migration_0012_depends_on_0011_and_defaults_false(self):
        loader = MigrationLoader(connection)
        key = ("breads", "0012_breadpage_gluten_free")
        self.assertIn(key, loader.disk_migrations)
        migration = loader.disk_migrations[key]
        self.assertIn(("breads", "0011_alter_breadpage_body"), migration.dependencies)
        op = migration.operations[0]
        self.assertEqual(op.model_name, "breadpage")
        self.assertEqual(op.name, "gluten_free")
        self.assertIs(op.field.default, False)

    def test_ac6_migration_0012_is_latest_breads_leaf(self):
        loader = MigrationLoader(connection)
        leaves = [n for n in loader.graph.leaf_nodes() if n[0] == "breads"]
        self.assertEqual(len(leaves), 1)
        ancestors = loader.graph.forwards_plan(leaves[0])
        self.assertIn(("breads", "0012_breadpage_gluten_free"), ancestors)
