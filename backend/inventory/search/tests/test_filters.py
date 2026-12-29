from django.test import TestCase

from inventory.models import Category, Product, Tag
from inventory.search.criteria import SearchCriteria
from inventory.search.repository import matching_products


class TagFilterTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        category = Category.objects.create(name="Fittings")
        cls.steel = Tag.objects.create(name="Steel")
        cls.outdoor = Tag.objects.create(name="Outdoor")
        cls.rated = Tag.objects.create(name="Rated")

        def product(name, stock, *tags):
            item = Product.objects.create(name=name, category=category, stock=stock)
            item.tags.set(tags)
            return item

        cls.partial = product("Partial match", 4, cls.steel)
        cls.both = product("Both required tags", 4, cls.steel, cls.outdoor)
        cls.alternative = product("Alternative only", 0, cls.rated)
        cls.overlap = product("Both groups", 4, cls.steel, cls.outdoor, cls.rated)

    def test_all_tags_in_a_group_are_required(self):
        criteria = SearchCriteria("", None, ((self.steel.pk, self.outdoor.pk),))
        matches = matching_products(Product.objects.all(), criteria)

        self.assertCountEqual(matches, [self.both, self.overlap])

    def test_alternatives_return_the_union_within_the_callers_scope(self):
        groups = ((self.steel.pk, self.outdoor.pk), (self.rated.pk,))
        criteria = SearchCriteria("", None, groups)
        all_products = matching_products(Product.objects.all(), criteria)
        available = matching_products(Product.objects.filter(stock__gt=0), criteria)

        self.assertCountEqual(all_products, [self.both, self.alternative, self.overlap])
        self.assertCountEqual(available, [self.both, self.overlap])
