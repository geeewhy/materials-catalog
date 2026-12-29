from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Category, Product, Tag


class SampleCatalogAdminTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_superuser("maintainer")
        self.client.force_login(self.user)
        self.seed = reverse("admin:inventory_product_seed")
        self.truncate = reverse("admin:inventory_product_truncate")
        self.reset = reverse("admin:inventory_product_reset")

    def test_seed_preserves_edits_and_reset_restores_fixture(self):
        self.assertContains(self.client.get(reverse("admin:inventory_product_changelist")), "Seed sample catalog")
        self.assertEqual(self.client.get(self.seed).status_code, 405)
        self.assertEqual(self.client.post(self.seed).status_code, 302)
        self.assertEqual(Product.objects.count(), 100)
        product = Product.objects.first()
        original_name = product.name
        product.name = "Custom item"
        product.save()
        self.client.post(self.seed)
        self.assertContains(self.client.get(self.reset), "Your catalog edits will be lost")
        product.refresh_from_db()
        self.assertEqual(product.name, "Custom item")
        self.assertEqual(self.client.post(self.reset).status_code, 302)
        product.refresh_from_db()
        self.assertEqual(product.name, original_name)

    def test_truncate_requires_confirmation_and_allows_reseeding(self):
        self.client.post(self.seed)
        self.assertContains(self.client.get(self.truncate), "The catalog will be empty")
        self.assertEqual(Product.objects.count(), 100)
        self.assertEqual(self.client.post(self.truncate).status_code, 302)
        for model in (Product, Category, Tag, Product.tags.through):
            self.assertFalse(model.objects.exists())
        self.client.post(self.seed)
        self.assertEqual(Product.objects.count(), 100)

    def test_staff_without_catalog_permissions_cannot_seed_or_reset(self):
        self.user.is_superuser = False
        self.user.save()
        for url in (self.seed, self.reset, self.truncate):
            self.assertEqual(self.client.post(url).status_code, 403)
