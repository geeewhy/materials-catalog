from django.core.management import call_command
from django.db import connection, transaction

from .models import Category, Product, Tag


def truncate_catalog():
    with connection.cursor() as cursor:
        cursor.execute(
            "TRUNCATE inventory_category, inventory_product, inventory_product_tags, inventory_tag "
            "RESTART IDENTITY"
        )


@transaction.atomic
def load_sample_catalog(*, reset=False):
    with connection.cursor() as cursor:
        cursor.execute(
            "LOCK TABLE inventory_category, inventory_product, inventory_product_tags, inventory_tag "
            "IN SHARE ROW EXCLUSIVE MODE"
        )
    if reset:
        Product.objects.all().delete()
        Category.objects.all().delete()
        Tag.objects.all().delete()
    elif any(model.objects.exists() for model in (Category, Product, Tag)):
        return False
    call_command("loaddata", "sample_catalog", verbosity=0)
    return True
