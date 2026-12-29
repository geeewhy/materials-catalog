from django.contrib.auth import get_user_model
from django.contrib.auth.models import AnonymousUser
from django.core.management import call_command
from django.http import HttpResponse
from django.test import RequestFactory, TestCase, override_settings

from config.local_admin import LocalCatalogAdmin, MAINTAINER_USERNAME


class LocalAdminTests(TestCase):
    @override_settings(LOCAL_ADMIN_PASSTHROUGH=True)
    def test_provisioning_is_repeatable_and_request_only_reads(self):
        call_command("provision_local_admin")
        call_command("provision_local_admin")
        request = RequestFactory().get("/admin/")
        request.user = AnonymousUser()
        with self.assertNumQueries(1):
            response = LocalCatalogAdmin(lambda req: HttpResponse())(request)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(request.user.has_perm("inventory.change_product"))
        self.assertFalse(request.user.has_perm("auth.change_user"))

    @override_settings(LOCAL_ADMIN_PASSTHROUGH=False)
    def test_disabled_provisioning_leaves_account_absent(self):
        call_command("provision_local_admin")
        self.assertFalse(get_user_model().objects.filter(username=MAINTAINER_USERNAME).exists())
