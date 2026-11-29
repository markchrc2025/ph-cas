"""B98: fixes from UAT retest 7 (29 Nov 2026)."""

import os

import frappe
from frappe.tests import IntegrationTestCase

from ph_cas.setup import roles as R


def _accountant():
    email = "b98.accountant@example.test"
    if not frappe.db.exists("User", email):
        u = frappe.get_doc({"doctype": "User", "email": email, "first_name": "B98", "send_welcome_email": 0})
        u.flags.ignore_permissions = True
        u.insert()
        u.add_roles(*[r for r in R.PROFILES[R.ACCOUNTANT] if frappe.db.exists("Role", r)])
    return email


class TestB98Retest7(IntegrationTestCase):
    def tearDown(self):
        frappe.set_user("Administrator")

    def test_accountant_reads_accounting_dimensions(self):  # retest 7 observation
        R.grant_read()
        R.grant_read()  # idempotent
        frappe.set_user(_accountant())
        self.assertTrue(frappe.has_permission("Accounting Dimension", "read"))
        self.assertFalse(frappe.has_permission("Accounting Dimension", "write"))
        frappe.get_list("Accounting Dimension")  # no PermissionError

    def test_managers_keep_their_rights(self):
        R.grant_read()
        perms = frappe.get_all("Custom DocPerm", filters={"parent": "Accounting Dimension", "role": "Accounts Manager"}, fields=["write"])
        self.assertTrue(perms and perms[0].write)

    def test_change_plan_is_a_button_opened_after_your_plan_closes(self):  # LDG-250
        path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "public", "js", "help.js")
        js = open(path).read()
        self.assertIn('<button type="button" class="btn btn-link btn-xs ph-change-plan"', js)
        self.assertNotIn('<a href="#" class="ph-change-plan"', js)
        self.assertIn("ph_cas.after_msgprint_closes(ph_cas.change_plan)", js)
        self.assertIn('one("hidden.bs.modal"', js)
        self.assertIn('${contact ? ` &middot; ${contact}` : ""}', js)  # no stray dot without a contact
        self.assertIn("text-decoration:underline", js)  # B99 (LDG-253): it still looks like a link
        self.assertIn("color:var(--blue-600", js)
