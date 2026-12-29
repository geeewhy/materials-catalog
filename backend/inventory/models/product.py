from django.db import models


class Product(models.Model):
    name = models.CharField(max_length=200)
    description = models.TextField()
    category = models.ForeignKey("inventory.Category", on_delete=models.PROTECT)
    stock = models.PositiveIntegerField(default=0, help_text="Total units on hand.")
    tags = models.ManyToManyField("inventory.Tag", blank=True, related_name="products")

    def __str__(self):
        return self.name
