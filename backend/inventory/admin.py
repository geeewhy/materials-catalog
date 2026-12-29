from django.contrib import admin, messages
from django.core.exceptions import PermissionDenied
from django.shortcuts import redirect
from django.template.response import TemplateResponse
from django.urls import path
from django.views.decorators.http import require_http_methods, require_POST
from mptt.admin import MPTTModelAdmin

from .models import Category, Product, Tag
from .sample_catalog import load_sample_catalog, truncate_catalog


@admin.register(Category)
class CategoryAdmin(MPTTModelAdmin):
    fields = ["name", "parent"]


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ["name", "category", "stock"]

    def get_urls(self):
        wrap = self.admin_site.admin_view
        return [
            path("seed/", wrap(require_POST(self.seed)), name="inventory_product_seed"),
            path("truncate/", wrap(require_http_methods(["GET", "POST"])(self.truncate)), name="inventory_product_truncate"),
            path("reset/", wrap(require_http_methods(["GET", "POST"])(self.reset)), name="inventory_product_reset"),
        ] + super().get_urls()

    def catalog_permissions(self, request, action):
        return request.user.has_perms([
            f"inventory.{action}_{model}" for model in ("product", "category", "tag")
        ])

    def changelist_view(self, request, extra_context=None):
        can_seed = self.catalog_permissions(request, "add")
        can_delete = self.catalog_permissions(request, "delete")
        return super().changelist_view(request, {
            **(extra_context or {}),
            "can_seed": can_seed,
            "can_reset": can_seed and can_delete,
            "can_truncate": can_delete,
        })

    def seed(self, request):
        if not self.catalog_permissions(request, "add"):
            raise PermissionDenied
        if load_sample_catalog():
            self.message_user(request, "Sample catalog loaded.")
        else:
            self.message_user(request, "Catalog already contains data. Seed requires an empty catalog.", messages.INFO)
        return redirect("admin:inventory_product_changelist")

    def truncate(self, request):
        if not self.catalog_permissions(request, "delete"):
            raise PermissionDenied
        if request.method == "POST":
            truncate_catalog()
            self.message_user(request, "Catalog emptied.")
            return redirect("admin:inventory_product_changelist")
        return TemplateResponse(request, "admin/inventory/product/confirm.html", {
            **self.admin_site.each_context(request),
            "title": "Truncate catalog?",
            "warning": "This permanently deletes all products, categories, tags, and stock counts. The catalog will be empty.",
            "button": "Empty catalog",
        })

    def reset(self, request):
        if not all(self.catalog_permissions(request, action) for action in ("add", "delete")):
            raise PermissionDenied
        if request.method == "POST":
            load_sample_catalog(reset=True)
            self.message_user(request, "Sample catalog restored.")
            return redirect("admin:inventory_product_changelist")
        return TemplateResponse(request, "admin/inventory/product/confirm.html", {
            **self.admin_site.each_context(request),
            "title": "Reset catalog?",
            "warning": "This replaces all products, categories, tags, and stock counts with the sample catalog. Your catalog edits will be lost.",
            "button": "Replace catalog with sample data",
        })


admin.site.register(Tag)
