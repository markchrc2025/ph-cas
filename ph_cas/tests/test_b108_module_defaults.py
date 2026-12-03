"""B108: the default modules, and CRM and Support as add-ons only the provider switches."""

import frappe
from frappe.tests import IntegrationTestCase

from ph_cas.modules import api

CLIENT = "b108-client@example.com"


class TestB108ModuleDefaults(IntegrationTestCase):
    def setUp(self):
        frappe.set_user("Administrator")
        if not frappe.db.exists("User", CLIENT):
            u = frappe.get_doc({"doctype": "User", "email": CLIENT, "first_name": "B108", "send_welcome_email": 0})
            u.insert(ignore_permissions=True)
            u.add_roles("System Manager")
        api.set_modules(["selling", "buying", "stock", "crm"])

    def tearDown(self):
        frappe.set_user("Administrator")
        api.set_modules([m["key"] for m in api.catalogue()])

    def test_default_set_and_addons_are_data(self):
        self.assertEqual(api.default_set(), ["selling", "buying", "stock"])
        self.assertEqual(set(api.addons()), {"crm", "support"})
        for industry, mods in api.presets().items():
            self.assertFalse(set(mods) & set(api.addons()), industry)

    def test_a_new_site_form_starts_with_the_default_ticks(self):
        meta = frappe.get_meta(api.DOCTYPE)
        defaults = {f.fieldname[7:]: f.default for f in meta.fields if f.fieldname.startswith("module_")}
        self.assertEqual({k for k, v in defaults.items() if str(v) == "1"}, {"selling", "buying", "stock"})

    def test_a_client_cannot_switch_an_addon(self):
        frappe.set_user(CLIENT)
        s = frappe.get_doc(api.DOCTYPE)
        s.module_support = 1
        with self.assertRaises(frappe.ValidationError) as e:
            s.save(ignore_permissions=True)
        self.assertIn("add-on", str(e.exception))
        s = frappe.get_doc(api.DOCTYPE)
        s.module_crm = 0  # nor switch a paid add-on off
        with self.assertRaises(frappe.ValidationError):
            s.save(ignore_permissions=True)

    def test_a_client_can_still_switch_the_other_modules(self):
        frappe.set_user(CLIENT)
        s = frappe.get_doc(api.DOCTYPE)
        s.module_projects = 1
        s.save(ignore_permissions=True)
        self.assertIn("projects", api.modules_on())

    def test_a_preset_keeps_the_addons_as_they_are(self):
        frappe.set_user(CLIENT)
        api.apply_preset("Services")
        self.assertEqual(sorted(api.modules_on()), ["buying", "crm", "selling"])

    def test_the_provider_switches_addons(self):
        api.set_modules(["selling", "support"])
        self.assertEqual(sorted(api.modules_on()), ["selling", "support"])
