"""B105 (owner, 2 Dec 2026): Business allows 3 companies; a row past its limit says what to do."""

import frappe
from frappe.tests import IntegrationTestCase

from ph_cas.hosting import tiers as T


class TestB105(IntegrationTestCase):
    def tearDown(self):
        T.set_tier("Internal")

    def test_business_allows_three_companies(self):
        self.assertEqual(T.TIERS["Business"]["max_companies"], 3)
        self.assertEqual(T.TIERS["Team"]["max_companies"], 1)
        self.assertIn("up to 3 companies", T.TIER_NOTES["Business"])

    def test_over_limit_row_says_what_to_do(self):
        T.set_tier("Solo")
        rows = {r["label"]: r for r in T.my_plan()["rows"]}
        companies = frappe.db.count("Company")
        row = rows["Companies"]
        self.assertEqual(row["over"], companies > 1)
        if row["over"]:
            self.assertEqual(row["fix"], "Reduce to 1 or change plan")

    def test_add_on_companies(self):
        T.set_tier("Business", max_companies=4)
        self.assertEqual(T.limits()["max_companies"], 4)
