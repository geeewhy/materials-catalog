from django.contrib import admin
from django.db import connection
from django.http import JsonResponse
from django.urls import path


def status(request):
    with connection.cursor() as cursor:
        cursor.execute("SELECT 1")
        cursor.fetchone()
    return JsonResponse({"status": "ready"})


from inventory.search import views
urlpatterns = [
    path("api/catalog/filters/", views.filters),
    path("api/products/", views.products),
    path("admin/", admin.site.urls),
    path("api/status/", status),
]
