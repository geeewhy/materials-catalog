from django.test import TestCase

from inventory.models import Category, Product, Tag

from .criteria import SearchCriteria
from .repository import matching_products


class CatalogSearchTests(TestCase):
    fixtures = ["sample_catalog"]

    def test_filter_options_include_parent_links(self):
        options = self.client.get("/api/catalog/filters/").json()
        categories = {item["name"]: item for item in options["categories"]}
        self.assertEqual(len(categories), 6)
        self.assertEqual(len(options["tags"]), 10)
        self.assertEqual(categories["Couplings"]["parent_id"], categories["Conduit fittings"]["id"])
        self.assertEqual(len(self.client.get("/api/products/").json()["results"]), 20)

    def test_listing_fetches_categories_and_tags_in_two_queries(self):
        with self.assertNumQueries(2):
            results = self.client.get("/api/products/").json()["results"]
        lamp = next(item for item in results if item["name"] == "Area work light")
        self.assertEqual(lamp["category"]["name"], "Lighting")
        self.assertCountEqual(
            [tag["name"] for tag in lamp["tags"]],
            ["Outdoor", "Rechargeable", "LED", "Portable"],
        )

    def test_category_includes_direct_and_nested_products(self):
        category = Category.objects.get(name="Conduit fittings")
        response = self.client.get("/api/products/", {"category": category.pk})
        names = {product["name"] for product in response.json()["results"]}
        self.assertIn("EMT locknut", names)
        self.assertIn("Rainproof EMT coupling", names)
        self.assertNotIn("Inspection lamp", names)

    def test_combined_filter_membership(self):
        ids = dict(Tag.objects.values_list("name", "pk"))
        params = {
            "q": "COMPRESSION",
            "category": Category.objects.get(name="Conduit fittings").pk,
            "tag_group": [f"{ids['Outdoor']},{ids['Steel']}", str(ids["Corrosion-resistant"])],
        }
        results = self.client.get("/api/products/", params).json()["results"]
        self.assertCountEqual([item["name"] for item in results], [
            "Rainproof EMT coupling", "Rainproof box connector",
            "Stainless EMT coupling", "Zinc EMT coupling",
        ])

    def test_tag_alternatives_preserve_caller_scope(self):
        ids = dict(Tag.objects.values_list("name", "pk"))
        criteria = SearchCriteria("", None, ((ids["Outdoor"],), (ids["LED"],)))
        scoped = matching_products(Product.objects.filter(stock__gt=0), criteria)
        self.assertFalse(scoped.filter(stock=0).exists())
        self.assertTrue(matching_products(Product.objects.all(), criteria).filter(stock=0).exists())

    def test_invalid_and_empty_results(self):
        for query in ({"tag_group": "1,"}, {"category": "-1"}):
            with self.subTest(query=query):
                self.assertEqual(self.client.get("/api/products/", query).status_code, 400)
        self.assertEqual(self.client.get("/api/products/", {"q": "unmatchable"}).json(), {"results": []})
