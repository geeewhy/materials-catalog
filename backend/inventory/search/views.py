from django.http import JsonResponse
from django.views.decorators.http import require_GET

from api.errors import handle_validation_errors
from api.pagination import InvalidPageNumber, paginate
from inventory.models import Category, Product, Tag

from .criteria import FilterBudgetExceeded, InvalidFilterId, SearchCriteria, SearchTermTooShort, parse_id
from .repository import in_category, matching_products


SEARCH_VALIDATION_ERRORS = {
    FilterBudgetExceeded: {"code": "filter_budget_exceeded"},
    InvalidFilterId: {},
    InvalidPageNumber: {"field": "page", "code": "invalid_page"},
    SearchTermTooShort: {"code": "search_term_too_short", "field": "q"},
}


@require_GET
@handle_validation_errors(SEARCH_VALIDATION_ERRORS)
def filters(request):
    tags = Tag.objects.all()
    if "category" in request.GET:
        category_id = parse_id(request.GET["category"])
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
@handle_validation_errors(SEARCH_VALIDATION_ERRORS)
def products(request):
    criteria = SearchCriteria.from_params(request.GET)
    matches = matching_products(Product.objects.all(), criteria)
    page = paginate(matches, request.GET.get("page", "1"))
    return JsonResponse({
        "results": [product_summary(product) for product in page],
        "page": page.number,
        "pages": page.paginator.num_pages,
        "total": page.paginator.count,
    })
