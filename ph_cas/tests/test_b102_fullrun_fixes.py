"""B102: fixes from the full UAT rerun (LDG-254, LDG-257 and the owner-approved observations)."""

import os

import frappe
from frappe.tests import IntegrationTestCase

from ph_cas.filenames import file_stem

APP = os.path.dirname(os.path.dirname(__file__))


def _read(*parts):
    return open(os.path.join(APP, *parts)).read()


class TestB102(IntegrationTestCase):
    def test_file_stem(self):  # LDG-257
        self.assertEqual(file_stem("UAT Bagong Bukas Corp."), "UAT_Bagong_Bukas_Corp")
        self.assertEqual(file_stem("Tala Trading Corporation"), "Tala_Trading_Corporation")
        self.assertEqual(file_stem("A & B, Inc."), "A_B_Inc")
        self.assertFalse(f"registration_pack_{file_stem('X Corp.')}.zip".endswith("..zip"))

    def test_onboarding_stays_when_all_done(self):  # LDG-257
        from ph_cas.home import dashboard

        frappe.defaults.clear_user_default("ph_home_hide_onboarding")
        ob = dashboard._onboarding(frappe.db.get_value("Company", {}, "name"))
        if ob is not None:
            self.assertIn("all_done", ob)
            self.assertEqual(ob["all_done"], ob["done"] == ob["total"] and ob["total"] > 0)

    def test_golive_words_opening_figures(self):
        src = _read("golive.py")
        self.assertIn("in the opening entry", src)
        self.assertIn("opening inventory", src)
        self.assertNotIn("with opening balances", src)
        self.assertNotIn("inventory account {0:,.2f}", src)

    def test_journal_entry_reads_submitted(self):
        js = _read("public", "js", "journal_entry_list.js")
        self.assertIn('__("Submitted")', js)
        self.assertIn("public/js/journal_entry_list.js", _read("hooks.py"))

    def test_item_name_not_copied(self):
        self.assertIn('"Item": "public/js/item.js"', _read("hooks.py"))

    def test_paper_check_refusal_names_the_pack(self):
        from ph_cas.invoicing import paper_check

        email = "b102.accountant@example.test"
        if not frappe.db.exists("User", email):
            u = frappe.get_doc({"doctype": "User", "email": email, "first_name": "B102", "send_welcome_email": 0})
            u.flags.ignore_permissions = True
            u.insert()
            u.add_roles("Accounts User")
        frappe.set_user(email)
        try:
            with self.assertRaises(frappe.PermissionError) as cm:
                paper_check.download(frappe.db.get_value("Company", {}, "name"))
            self.assertIn("print pack for the paper check", str(cm.exception))
        finally:
            frappe.set_user("Administrator")
