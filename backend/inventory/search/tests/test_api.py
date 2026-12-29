from django.test import TestCase

from inventory.models import Category, Product, Tag


class CatalogApiTests(TestCase):
    fixtures = ["sample_catalog"]

    def test_filter_options_include_parent_links(self):
        options = self.client.get("/api/catalog/filters/").json()
        categories = {item["name"]: item for item in options["categories"]}
        self.assertEqual(len(categories), 6)
        self.assertEqual(len(options["tags"]), 10)
        self.assertEqual(categories["Couplings"]["parent_id"], categories["Conduit fittings"]["id"])
        self.assertEqual(self.client.get("/api/products/").json()["total"], 100)

    def test_tag_options_follow_category_subtree(self):
        root = Category.objects.get(name="Conduit fittings")
        child = Category.objects.get(name="Couplings")
        empty = Category.objects.create(name="Empty branch")

        def options(category):
            response = self.client.get("/api/catalog/filters/", {"category": category.pk})
            return [tag["name"] for tag in response.json()["tags"]]

        self.assertCountEqual(options(root), [
            "Steel", "Compression", "Outdoor", "Indoor", "Insulated", "Corrosion-resistant", "Aluminum",
        ])
        self.assertNotIn("Insulated", options(child))
        self.assertEqual(options(empty), [])
        self.assertEqual(self.client.get("/api/catalog/filters/", {"category": "abc"}).status_code, 400)

    def test_listing_counts_and_fetches_page_with_tags(self):
        with self.assertNumQueries(3):
            results = self.client.get("/api/products/").json()["results"]

        lamp = next(item for item in results if item["name"] == "Area work light")

        self.assertEqual(lamp["category"]["name"], "Lighting")
        self.assertCountEqual(
            [tag["name"] for tag in lamp["tags"]],
            ["Outdoor", "Rechargeable", "LED", "Portable"],
        )

    def test_pages_are_disjoint_and_out_of_range_clamps_to_last_page(self):
        category = Category.objects.get(name="Lighting")
        Product.objects.create(name="Extra lamp", category=category)
        first = self.client.get("/api/products/").json()
        last = self.client.get("/api/products/", {"page": 99}).json()
        self.assertEqual((first["total"], first["pages"], len(first["results"])), (101, 6, 20))
        self.assertEqual((last["page"], len(last["results"])), (6, 1))
        self.assertNotIn(last["results"][0]["id"], [item["id"] for item in first["results"]])
        self.assertEqual(self.client.get("/api/products/", {"page": 0}).status_code, 400)

    def test_category_includes_direct_and_nested_products(self):
        category = Category.objects.get(name="Conduit fittings")
        response = self.client.get("/api/products/", {"category": category.pk}).json()
        names = {product["name"] for product in response["results"]}
        for page in range(2, response["pages"] + 1):
            batch = self.client.get("/api/products/", {"category": category.pk, "page": page}).json()
            names.update(item["name"] for item in batch["results"])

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

    def test_description_matches_stemmed_terms_in_any_order(self):
        category = Category.objects.get(name="Lighting")
        matching = Product.objects.create(name="Site light", description="Mounted beacon", category=category)
        Product.objects.create(name="Beacon mount", description="Fixed bracket", category=category)
        results = self.client.get("/api/products/", {"q": "BEACONS mount"}).json()["results"]
        self.assertEqual([item["id"] for item in results], [matching.pk])

        matching.description = "Replacement bracket"
        matching.save()
        self.assertEqual(self.client.get("/api/products/", {"q": "beacons mount"}).json()["results"], [])

    def test_last_word_matches_description_prefix(self):
        def names(query):
            response = self.client.get("/api/products/", {"q": query})
            return {product["name"] for product in response.json()["results"]}

        self.assertEqual(names("connect"), {
            "Aluminum box connector", "Flexible conduit connector",
            "Insulated throat connector", "Rainproof box connector",
        })
        self.assertEqual(names("aluminum conn"), {"Aluminum box connector"})
        self.assertEqual(names("aluminum | conn"), {"Aluminum box connector"})

    def test_description_results_sort_by_rank_then_name(self):
        category = Category.objects.get(name="Lighting")
        for name, description in [
            ("Alpha", "beacon"), ("Beta", "beacon"), ("Zulu", "beacon beacon beacon"),
        ]:
            Product.objects.create(name=name, description=description, category=category)
        results = self.client.get("/api/products/", {"q": "beacon"}).json()["results"]

        self.assertEqual([item["name"] for item in results], ["Zulu", "Alpha", "Beta"])

    def test_filter_budget_counts_ids_across_groups_and_category(self):
        groups = ["1,2,3,4,5", "6,7,8,9,10"]
        self.assertEqual(self.client.get("/api/products/", {"tag_group": groups}).status_code, 200)
        for params in [
            {"category": "1", "tag_group": groups},
            {"tag_group": ["1"] * 11},
            {"tag_group": ",".join(["1"] * 11)},
        ]:
            with self.subTest(params=params), self.assertNumQueries(0):
                response = self.client.get("/api/products/", params)
                self.assertEqual(response.status_code, 400)
                self.assertEqual(response.json()["code"], "filter_budget_exceeded")

    def test_filter_budget_excludes_description_and_page(self):
        params = {"q": "steel", "page": "1", "category": "1", "tag_group": "1,2,3,4,5,6,7,8,9"}
        self.assertEqual(self.client.get("/api/products/", params).status_code, 200)

    def test_minimum_description_length(self):
        for term in ["x", " ab "]:
            with self.subTest(term=term):
                response = self.client.get("/api/products/", {"q": term})
                self.assertEqual(response.status_code, 400)
                self.assertEqual(response.json(), {
                    "field": "q",
                    "code": "search_term_too_short",
                    "error": "Enter at least 3 characters to search descriptions.",
                })
        for term in ["", "   ", " con "]:
            with self.subTest(term=term):
                response = self.client.get("/api/products/", {"q": term})
                self.assertEqual(response.status_code, 200)
                self.assertTrue(response.json()["results"])

    def test_invalid_and_empty_results(self):
        for query in ({"tag_group": "1,"}, {"category": "-1"}):
            with self.subTest(query=query):
                self.assertEqual(self.client.get("/api/products/", query).status_code, 400)
        self.assertEqual(self.client.get("/api/products/", {"q": "unmatchable"}).json()["results"], [])
