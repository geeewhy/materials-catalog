from django.contrib import admin
from mptt.admin import MPTTModelAdmin

from .models import Category, Product, Tag


@admin.register(Category)
class CategoryAdmin(MPTTModelAdmin):
    fields = ["name", "parent"]


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ["name", "category", "stock"]

admin.site.register(Tag)
