from django.contrib.auth import get_user_model
from django.http import HttpResponseForbidden

MAINTAINER_USERNAME = "local-catalog-maintainer"


def is_local_maintainer(user):
    return user.is_active and user.is_staff and not user.is_superuser and not user.has_usable_password()


class LocalCatalogAdmin:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.path_info.startswith("/admin/") and request.user.is_anonymous:
            user = get_user_model().objects.filter(username=MAINTAINER_USERNAME).first()
            if user is None or not is_local_maintainer(user):
                return HttpResponseForbidden("Local maintainer account is unavailable.")
            request.user = user
        return self.get_response(request)
