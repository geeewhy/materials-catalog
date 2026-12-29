from django.test import TestCase

from .models import Category, Product, Tag


class ProductTagTests(TestCase):
    def test_shared_tag_can_be_removed_from_one_product(self):
        category = Category.objects.create(name="Lighting")
        lamp = Product.objects.create(name="Lamp", category=category)
        torch = Product.objects.create(name="Torch", category=category)
        portable = Tag.objects.create(name="Portable")

        lamp.tags.add(portable)
        torch.tags.add(portable)
        lamp.tags.remove(portable)

        self.assertFalse(lamp.tags.exists())
        self.assertQuerySetEqual(portable.products.all(), [torch])
