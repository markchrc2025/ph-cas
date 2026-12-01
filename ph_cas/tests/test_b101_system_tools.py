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
                            {"link_type": "Sidebar", "link_to": "Data", "title": "Data"},
                            {"link_type": "Sidebar", "link_to": "Studio", "title": "Studio"},
                            {"link_type": "Sidebar", "link_to": "Flow", "title": "Flow"},
                            {"link_type": "Sidebar", "link_to": "Printing", "title": "Printing"},
                            {"link_type": "Sidebar", "link_to": "Geo", "title": "Geo"}],
                 "ph_cas": [{"link_type": "Sidebar", "link_to": "Sentire Ledger", "title": "Sentire Ledger"},
                            {"link_type": "Sidebar", "link_to": "Studio", "title": "Studio"}]},
        "navbar_settings": {"help_dropdown": [{"item_label": "About"}, {"item_label": "System Health"}, {"item_label": "Frappe Support"}]},
        "user": {"can_read": ["User", "Studio App", "Flow Session", "Sales Invoice"], "can_create": ["Flow Agent", "User"]},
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
        self.assertEqual([e["title"] for e in b.dock["frappe"]], ["Users", "Data"])  # B102: an allow list
        self.assertEqual([e["title"] for e in b.dock["ph_cas"]], ["Sentire Ledger"])
        self.assertEqual(fw["app_title"], "Users and data")
        self.assertEqual([i["item_label"] for i in b.navbar_settings["help_dropdown"]], ["About"])
        self.assertEqual(b.user["can_read"], ["User", "Sales Invoice"])
        self.assertEqual(b.user["can_create"], ["User"])
        self.assertIn("System", b.module_sidebars)  # still reachable by address
        self.assertTrue([a for a in b.app_data if a["app_name"] == "ph_cas"][0]["on_apps_screen"])

    def test_provider_keeps_everything(self):
        frappe.set_user("Administrator")
        b = _boot()
        R.hide_system_tools(b)
        self.assertEqual(len(b.dock["frappe"]), 12)
        self.assertEqual(len(b.navbar_settings["help_dropdown"]), 3)
        self.assertTrue(b.app_data[0]["on_apps_screen"])

    def test_flow_launcher_stripped_for_client(self):
        from types import SimpleNamespace

        class R:
            mimetype = "text/html"

            def __init__(self, html):
                self.html = html

            def get_data(self, as_text=True):
                return self.html

            def set_data(self, html):
                self.html = html

        page = '<html><body>x<script src="/assets/frappe/dist/js/flow_launcher.bundle.ABC.js" defer data-island="y"></script></body></html>'
        frappe.set_user(_owner())
        r = R(page)
        from ph_cas.setup.roles import strip_flow_launcher

        strip_flow_launcher(response=r, request=SimpleNamespace())
        self.assertNotIn("flow_launcher", r.html)
        frappe.set_user("Administrator")
        r2 = R(page)
        strip_flow_launcher(response=r2, request=SimpleNamespace())
        self.assertIn("flow_launcher", r2.html)
