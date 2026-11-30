"""B100: no internal or upstream names on screen (LDG-169); the BIR return's actions in one menu (LDG-191)."""

import csv
import json
import os

import frappe
from frappe.tests import IntegrationTestCase

APP = os.path.dirname(os.path.dirname(__file__))


class TestB100(IntegrationTestCase):
    def test_plan_names_the_modules(self):  # LDG-169
        from ph_cas.hosting.tiers import my_plan

        p = my_plan()
        self.assertEqual(len(p["modules_on_labels"]), len(p["modules_on"]))
        for label in p["modules_on_labels"]:
            self.assertTrue(label[0].isupper(), label)  # "Selling", "CRM", not "selling", "crm"

    def test_no_decision_tags_in_field_help(self):  # LDG-169
        for path in ("ph_cas/doctype/bir_series/bir_series.json", "ph_cas/doctype/ph_cas_settings/ph_cas_settings.json"):
            d = json.load(open(os.path.join(APP, path)))
            for f in d["fields"]:
                self.assertNotIn("Decision D", f.get("description") or "", f["fieldname"])

    def test_upstream_texts_are_renamed(self):  # LDG-169
        rows = dict(r[:2] for r in csv.reader(open(os.path.join(APP, "translations", "en.csv"))) if len(r) >= 2)
        for src in ("ERPNext will make a stock ledger entry for each transaction of this item. Keep unchecked for non-stock or service items.",
                    "TDS/TCS is calculated at the rate defined here on every payment from this customer.",
                    "TDS / withholding tax category applied when paying this supplier"):
            self.assertIn(src, rows)
            for word in ("ERPNext", "TDS", "TCS"):
                self.assertNotIn(word, rows[src])

    def test_return_actions_in_one_menu(self):  # LDG-191
        js = open(os.path.join(APP, "ph_cas", "doctype", "ph_tax_return", "ph_tax_return.js")).read()
        for label in ('"Refresh from books"', '"Attach BIR confirmation"', '"Open amendment"'):
            i = js.index(label)
            self.assertIn('__("Return")', js[i:i + 700], label)
        self.assertIn('url && window.open(url)), __("Return")', js)
