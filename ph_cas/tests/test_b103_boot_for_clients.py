"""B103 (LDG-258): the whole boot builds for client users; hiding menus never breaks a page."""

import frappe
from frappe.tests import IntegrationTestCase

from ph_cas.setup import roles as R


def _user(email, roles):
    if not frappe.db.exists("User", email):
        u = frappe.get_doc({"doctype": "User", "email": email, "first_name": "B103", "send_welcome_email": 0})
        u.flags.ignore_permissions = True
        u.insert()
        u.add_roles(*[r for r in roles if frappe.db.exists("Role", r)])
    return email


class TestB103(IntegrationTestCase):
    def tearDown(self):
        frappe.set_user("Administrator")

    def _boot(self, email):
        from frappe.boot import get_bootinfo

        frappe.set_user(email)
        frappe.local.boot = None
        b = get_bootinfo()
        for hook in frappe.get_hooks("extend_bootinfo"):  # as frappe.sessions.get does on a page load
            frappe.get_attr(hook)(bootinfo=b)
        return b

    def test_owner_boot_builds(self):
        b = self._boot(_user("b103.owner@example.test", R.PROFILES[R.OWNER]))
        labels = [R._get(i, "item_label") for i in (R._get(b.navbar_settings, "help_dropdown") or [])]
        self.assertNotIn("System Health", labels)

    def test_staff_and_accountant_boot_builds(self):
        self._boot(_user("b103.staff@example.test", R.PROFILES[R.STAFF]))
        self._boot(_user("b103.accountant@example.test", R.PROFILES[R.ACCOUNTANT]))

    def test_cached_navbar_settings_untouched(self):
        before = [i.item_label for i in frappe.get_cached_doc("Navbar Settings").help_dropdown]
        self._boot(_user("b103.owner@example.test", R.PROFILES[R.OWNER]))
        after = [i.item_label for i in frappe.get_cached_doc("Navbar Settings").help_dropdown]
        self.assertEqual(before, after)

    def test_a_broken_part_does_not_break_the_boot(self):
        frappe.set_user(_user("b103.owner@example.test", R.PROFILES[R.OWNER]))
        b = frappe._dict({"navbar_settings": object(), "app_data": "x", "dock": None, "user": None})
        R.hide_system_tools(b)  # no exception
