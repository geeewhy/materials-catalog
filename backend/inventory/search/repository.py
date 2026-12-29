from django.contrib.postgres.search import SearchQuery, SearchRank, SearchVector
from django.db.models import Exists, OuterRef, Q, Subquery

from inventory.models import Category, Product


def description_query(text):
    words = text.rsplit(maxsplit=1)
    last = words[-1]
    if not last.isalnum():
        return SearchQuery(text, config="english")
    prefix = SearchQuery(f"{last}:*", config="english", search_type="raw")
    if len(words) == 1:
        return prefix
    return SearchQuery(words[0], config="english") & prefix


def in_category(products, category_id):
    root = Category.objects.filter(pk=category_id)
    return products.filter(
        category__tree_id=Subquery(root.values("tree_id")),
        category__lft__gte=Subquery(root.values("lft")),
        category__lft__lte=Subquery(root.values("rght")),
    )


def matching_products(products, criteria):
    ordering = ["name", "pk"]

    if criteria.description:
        vector = SearchVector("description", config="english")
        query = description_query(criteria.description)
        products = products.alias(document=vector, relevance=SearchRank(vector, query)).filter(document=query)
        ordering.insert(0, "-relevance")

    if criteria.category_id is not None:
        products = in_category(products, criteria.category_id)
    membership = Product.tags.through.objects.filter(product_id=OuterRef("pk"))
    alternatives = Q()

    for group in criteria.tag_groups:
        required = Q()
        for tag_id in group:
            required &= Q(Exists(membership.filter(tag_id=tag_id)))
        alternatives |= required

    return products.filter(alternatives).select_related("category").prefetch_related("tags").order_by(*ordering)
