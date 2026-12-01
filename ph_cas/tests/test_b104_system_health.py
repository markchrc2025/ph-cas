"""B104 (LDG-259): System Health is the provider's: hidden in the client's Help, refused if opened."""

import frappe
from frappe.tests import IntegrationTestCase

from ph_cas import branding
from ph_cas.setup import roles as R


def _owner():
    email = "b104.owner@example.test"
    if not frappe.db.exists("User", email):
        u = frappe.get_doc({"doctype": "User", "email": email, "first_name": "B104", "send_welcome_email": 0})
        u.flags.ignore_permissions = True
        u.insert()
        u.add_roles(*[r for r in R.PROFILES[R.OWNER] if frappe.db.exists("Role", r)])
    return email


class TestB104(IntegrationTestCase):
    def tearDown(self):
        frappe.set_user("Administrator")

    def test_help_row_is_provider_only(self):
        branding._navbar_settings(branding.product_name())
        rows = {r.item_label: r for r in frappe.get_single("Navbar Settings").help_dropdown}
        if "System Health" in rows:
            self.assertEqual(rows["System Health"].condition, branding.PROVIDER_CONDITION)
        self.assertIn("ph_cas_user", branding.PROVIDER_CONDITION)

    def test_session_boot_tells_the_page_who_is_provider(self):
        from frappe.sessions import get

        email = _owner()
        frappe.set_user(email)
        frappe.cache.hdel("bootinfo", email)
        if not hasattr(frappe.local, "request"):
            frappe.local.request = None  # frappe.sessions.get reads it; tests run outside a request
        from unittest import mock

        # the CI bench has no built assets; the asset lists are not what this test is about
        with mock.patch("frappe.sessions.get_ui_islands", return_value={}), mock.patch("frappe.sessions.get_assets_json", return_value={}):
            b = get()  # the boot the page receives, after the framework's own last changes
        self.assertFalse(b.ph_cas_user["provider_staff"])

    def test_client_owner_cannot_open_system_health(self):
        self.assertFalse(R.system_health_permission(user=_owner()))
        self.assertIsNone(R.system_health_permission(user="Administrator"))
        self.assertIn("System Health Report", frappe.get_hooks("has_permission"))
