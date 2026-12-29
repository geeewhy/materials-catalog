from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from config.local_admin import MAINTAINER_USERNAME, is_local_maintainer


class Command(BaseCommand):
    help = "Provision the local catalog maintainer."

    @transaction.atomic
    def handle(self, *args, **options):
        if not settings.LOCAL_ADMIN_PASSTHROUGH:
            return
        user, _ = get_user_model().objects.get_or_create(
            username=MAINTAINER_USERNAME, defaults={"is_staff": True, "password": "!"},
        )
        if not is_local_maintainer(user):
            raise CommandError("Local maintainer account is unavailable.")
        user.user_permissions.set(Permission.objects.filter(content_type__app_label="inventory"))
