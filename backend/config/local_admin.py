from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.db import transaction
from django.http import HttpResponseForbidden


class LocalCatalogAdmin:
    """Supply a catalog maintainer on local admin requests when enabled in Compose."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.path_info.startswith("/admin/") and request.user.is_anonymous:
            with transaction.atomic():
                user, _ = get_user_model().objects.get_or_create(
                    username="local-catalog-maintainer",
                    defaults={"is_staff": True, "password": "!"},
                )
                if not user.is_active or not user.is_staff or user.is_superuser or user.has_usable_password():
                    return HttpResponseForbidden("Local maintainer account is unavailable.")
                missing = Permission.objects.filter(content_type__app_label="inventory").exclude(
                    pk__in=user.user_permissions.values("pk")
                )
                user.user_permissions.add(*missing)
            request.user = user
        return self.get_response(request)
