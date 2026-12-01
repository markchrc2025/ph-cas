"""B77 (Sentire UAT Standard v1.0): what a separate UAT session needs on staging.

- The build stamp, readable without signing in (build_info), so the tester can match it to the
  workbook's Cover.
- UAT accounts, seeded with the staging site and kept in its snapshot, one per role set (B79):
  Owner, Accounting Manager, Accountant and Staff for Company A (the demo company), the first three
  also for Companies C and D (fresh companies for go-live and for imports), and an Accountant for
  Company B, the other tenant. User
  Permissions keep each to its companies, so "Company B cannot open Company A's record" is
  testable. The password is STAGING_UAT_PASSWORD (Dokploy); it is never written anywhere else.
  The addresses are plus-addresses of the test mailbox.
- Outgoing mail on staging goes only to the test mailbox, whoever it was addressed to.
"""

from __future__ import annotations

import os

import frappe
from frappe import _

TEST_MAILBOX = "mcrc.business.solutions@gmail.com"
COMPANY_A = "Tala Trading Corporation"
COMPANY_B = "UAT Company B Corp."
COMPANY_C = "UAT Bagong Simula Corp."  # fresh: go-live
COMPANY_D = "UAT Bagong Bukas Corp."  # fresh: imports


def _plus(tag: str) -> str:
    local, domain = mailbox().split("@")
    return f"{local}+{tag}@{domain}"


def mailbox() -> str:
    return os.environ.get("STAGING_TEST_MAILBOX") or TEST_MAILBOX


def accounts() -> list[dict]:
    return [
        {"email": _plus("uat-owner-a"), "first_name": "UAT Owner", "last_name": "A", "profile": "Owner", "companies": [COMPANY_A, COMPANY_C, COMPANY_D]},
        {"email": _plus("uat-acctmgr-a"), "first_name": "UAT Accounting Manager", "last_name": "A", "profile": "Accounting Manager", "companies": [COMPANY_A, COMPANY_C, COMPANY_D]},
        {"email": _plus("uat-accountant-a"), "first_name": "UAT Accountant", "last_name": "A", "profile": "Accountant", "companies": [COMPANY_A, COMPANY_C, COMPANY_D]},
        {"email": _plus("uat-staff-a"), "first_name": "UAT Staff", "last_name": "A", "profile": "Staff", "companies": [COMPANY_A]},
        {"email": _plus("uat-accountant-b"), "first_name": "UAT Accountant", "last_name": "B", "profile": "Accountant", "companies": [COMPANY_B]},
    ]


# B79 renamed the role sets; these earlier UAT addresses are switched off when found
RETIRED = ("uat-bookkeeper-a", "uat-cashier-a", "uat-bookkeeper-b")


@frappe.whitelist(allow_guest=True)
def build_info() -> dict:
    from ph_cas import buildstamp

    return {"product": "Sentire Ledger", "version": buildstamp.version(), "build": buildstamp.build()}


def _company(name, abbr, tin, method="Periodic"):
    from ph_cas.qa.fullpass import _trading_company

    if not frappe.db.exists("Company", name):
        _trading_company(name, abbr, method, tin)
    return name


def seed_uat():
    """Called from ph_cas.qa.api.seed on the staging site's first start (and safe to run again)."""
    from ph_cas.qa.api import require_staging
    from ph_cas.setup import roles

    require_staging()
    frappe.set_user("Administrator")
    _company(COMPANY_B, "UATB", "000-905-201")
    _company(COMPANY_C, "UATC", "000-905-202")
    _company(COMPANY_D, "UATD", "000-905-203")
    roles.setup()
    password = os.environ.get("STAGING_UAT_PASSWORD")
    for tag in RETIRED:
        if frappe.db.exists("User", _plus(tag)):
            frappe.db.set_value("User", _plus(tag), "enabled", 0)
    for a in accounts():
        if not frappe.db.exists("User", a["email"]):
            frappe.get_doc({"doctype": "User", "email": a["email"], "first_name": a["first_name"], "last_name": a["last_name"],
                            "send_welcome_email": 0, "user_type": "System User", "role_profiles": [{"role_profile": a["profile"]}]}).insert(ignore_permissions=True)
        u = frappe.get_doc("User", a["email"])
        u.enabled = 1
        u.flags.ignore_permissions = True
        u.save()
        have = set(frappe.get_all("User Permission", filters={"user": a["email"], "allow": "Company"}, pluck="for_value"))
        for c in a["companies"]:
            if c not in have and frappe.db.exists("Company", c):
                frappe.get_doc({"doctype": "User Permission", "user": a["email"], "allow": "Company", "for_value": c, "apply_to_all_doctypes": 1,
                                "is_default": 1 if c == a["companies"][0] else 0}).insert(ignore_permissions=True)
        if password:
            from frappe.utils.password import update_password

            update_password(a["email"], password)
    _uat_tier()
    frappe.db.commit()
    return [a["email"] for a in accounts()]


def _uat_tier():
    """B95: staging runs as a client on Team, paid 30 days ahead, so Help > Your plan > Change
    plan can be tested (an upgrade to Business applies at once; a downgrade the site does not
    fit is refused). Users, companies and branches are not limited, so the other workbooks are
    not stopped by Team's limits. Only on the first seed: a tier the run changed stays."""
    from frappe.utils import add_days, today

    from ph_cas.hosting.tiers import set_tier

    if (frappe.db.get_single_value("PH CAS Settings", "subscription_tier") or "Internal") == "Internal":
        set_tier("Team", subscription_until=add_days(today(), 30), max_users=0, max_companies=0, max_branches=0, monthly_invoice_limit=0)


@frappe.whitelist()
def check_accounts() -> list[dict]:
    """Definition of Ready: each UAT account exists, is enabled, has its role set and companies, and
    signs in with STAGING_UAT_PASSWORD. Reports yes or no; never shows the password."""
    from frappe.utils.password import check_password

    from ph_cas.qa.api import require_staging
    from ph_cas.setup.roles import role_set

    require_staging()
    frappe.only_for("System Manager")
    password = os.environ.get("STAGING_UAT_PASSWORD")
    out = []
    for a in accounts():
        row = {"user": a["email"], "exists": bool(frappe.db.exists("User", a["email"]))}
        if row["exists"]:
            row["enabled"] = bool(frappe.db.get_value("User", a["email"], "enabled"))
            row["role_set"] = role_set(a["email"])
            row["companies"] = sorted(frappe.get_all("User Permission", filters={"user": a["email"], "allow": "Company"}, pluck="for_value"))
            try:
                check_password(a["email"], password or "", delete_tracker_cache=False)
                row["signs_in"] = True
            except Exception:
                row["signs_in"] = False
        out.append(row)
    return out


def redirect_staging_mail(doc, method=None):
    """Email Queue before_insert: on staging every mail goes to the test mailbox only."""
    from ph_cas.qa.api import is_staging

    if not is_staging():
        return
    box = mailbox()
    for r in doc.get("recipients") or []:
        r.recipient = box
    if doc.get("show_as_cc"):
        doc.show_as_cc = ""


@frappe.whitelist()
def check_pages() -> list[dict]:
    """Definition of Ready, past sign-in (B103 LDG-258, B104 LDG-259): builds, as each UAT account,
    the same boot the first page after sign-in receives (frappe.sessions.get, which runs the boot
    hooks and then puts the framework's own Navbar Settings back), and reports whether it loads and
    the Help items the page shows: rows not hidden whose condition holds. Staging only."""
    from frappe.sessions import get as session_boot

    from ph_cas.qa.api import require_staging

    require_staging()
    frappe.only_for("System Manager")
    me = frappe.session.user
    out = []
    for a in accounts():
        row = {"user": a["email"]}
        if not frappe.db.exists("User", a["email"]):
            out.append({**row, "loads": False, "error": "no such user"})
            continue
        try:
            frappe.set_user(a["email"])
            frappe.cache.hdel("bootinfo", a["email"])
            if not hasattr(frappe.local, "request"):
                frappe.local.request = None
            b = session_boot()
            row["loads"] = True
            provider = bool((b.get("ph_cas_user") or {}).get("provider_staff"))
            nav = b.get("navbar_settings")
            items = (nav.get("help_dropdown") if nav else None) or []
            shown = []
            for i in items:
                g = (lambda k: i.get(k)) if hasattr(i, "get") else (lambda k: getattr(i, k, None))
                if g("hidden"):
                    continue
                cond = (g("condition") or "").strip()
                if cond and "ph_cas_user" in cond and not provider:
                    continue
                shown.append(g("item_label"))
            row["help_shown"] = shown
            fw = [x for x in (b.get("app_data") or []) if isinstance(x, dict) and x.get("app_name") == "frappe"]
            row["framework_rail"] = [e.get("title") for e in (fw[0].get("dock") or [])] if fw else []
            row["system_health_allowed"] = frappe.has_permission("System Health Report", "read", user=a["email"]) and \
                not (frappe.get_hooks("has_permission").get("System Health Report") and frappe.get_attr(frappe.get_hooks("has_permission")["System Health Report"][-1])(user=a["email"]) is False)
        except Exception as e:
            row["loads"] = False
            row["error"] = f"{type(e).__name__}: {e}"
        finally:
            frappe.set_user(me)
            frappe.cache.hdel("bootinfo", a["email"])
        out.append(row)
    return out
