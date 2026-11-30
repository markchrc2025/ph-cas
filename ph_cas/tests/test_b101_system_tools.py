"""B101 (LDG-170): the framework's admin areas show only to the provider."""

import frappe
from frappe.tests import IntegrationTestCase

from ph_cas.setup import roles as R


def _boot():
    return frappe._dict({
        "app_data": [{"app_name": "frappe", "on_apps_screen": 1, "dock": [{"title": "Build"}, {"title": "Users"}]},
                     {"app_name": "ph_cas", "on_apps_screen": 1}],
        "dock": {"frappe": [{"link_type": "Sidebar", "link_to": "Build", "title": "Build"},
                            {"link_type": "Sidebar", "link_to": "Website", "title": "Website"},
                            {"link_type": "Sidebar", "link_to": "Workflow", "title": "Workflow"},
                            {"link_type": "Sidebar", "link_to": "Automation", "title": "Automation"},
                            {"link_type": "Sidebar", "link_to": "Integrations", "title": "Integrations"},
                            {"link_type": "Sidebar", "link_to": "System", "title": "System"},
                            {"link_type": "Sidebar", "link_to": "Users", "title": "Users"},
                            {"link_type": "Sidebar", "link_to": "Data", "title": "Data"}]},
        "module_sidebars": {"System": {}, "Users": {}},
    })


def _owner():
    email = "b101.owner@example.test"
    if not frappe.db.exists("User", email):
        u = frappe.get_doc({"doctype": "User", "email": email, "first_name": "B101", "send_welcome_email": 0})
        u.flags.ignore_permissions = True
        u.insert()
        u.add_roles("System Manager")
    return email


class TestB101(IntegrationTestCase):
    def tearDown(self):
        frappe.set_user("Administrator")

    def test_owner_sees_no_system_tools(self):
        frappe.set_user(_owner())
        b = _boot()
        R.hide_system_tools(b)
        fw = [a for a in b.app_data if a["app_name"] == "frappe"][0]
        self.assertFalse(fw["on_apps_screen"])
        self.assertEqual([e["title"] for e in fw["dock"]], ["Users"])
        self.assertEqual([e["title"] for e in b.dock["frappe"]], ["Users", "Data"])
        self.assertIn("System", b.module_sidebars)  # still reachable by address
        self.assertTrue([a for a in b.app_data if a["app_name"] == "ph_cas"][0]["on_apps_screen"])

    def test_provider_keeps_everything(self):
        frappe.set_user("Administrator")
        b = _boot()
        R.hide_system_tools(b)
        self.assertEqual(len(b.dock["frappe"]), 8)
        self.assertTrue(b.app_data[0]["on_apps_screen"])
