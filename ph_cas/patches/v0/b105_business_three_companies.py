"""B105 (owner, 2 Dec 2026): Business allows 3 companies. Sites already on Business keep any add-on
they were given; only the old plan figure of 1 is raised to 3."""

import frappe


def execute():
    if not frappe.db.exists("DocType", "PH CAS Settings"):
        return
    s = frappe.get_single("PH CAS Settings")
    if (s.get("subscription_tier") or "") == "Business" and int(s.get("max_companies") or 0) == 1:
        frappe.db.set_single_value("PH CAS Settings", "max_companies", 3)
