from django.http import JsonResponse
from django.views.decorators.http import require_GET

from inventory.models import Category, Product, Tag

from .criteria import SearchCriteria, parse_id
from .repository import in_category, matching_products


@require_GET
def filters(request):
    tags = Tag.objects.all()
    if "category" in request.GET:
        try:
            category_id = parse_id(request.GET["category"])
        except ValueError as error:
            return JsonResponse({"error": str(error)}, status=400)
        branch = in_category(Product.objects.all(), category_id)
        tags = tags.filter(products__in=branch).distinct()
    return JsonResponse({
        "categories": list(Category.objects.values("id", "name", "parent_id")),
        "tags": list(tags.values("id", "name")),
    })


def product_summary(product):
    return {
        "id": product.pk,
        "name": product.name,
        "description": product.description,
        "stock": product.stock,
        "category": {"id": product.category_id, "name": product.category.name},
        "tags": [{"id": tag.pk, "name": tag.name} for tag in product.tags.all()],
    }


@require_GET
def products(request):
    try:
        criteria = SearchCriteria.from_params(request.GET)
    except ValueError as error:
        return JsonResponse({"error": str(error)}, status=400)
    matches = matching_products(Product.objects.all(), criteria)
    return JsonResponse({"results": [product_summary(product) for product in matches]})
