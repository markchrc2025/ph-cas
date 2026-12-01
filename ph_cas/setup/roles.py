"""B69 (QA pass 4), B79 (four role sets): ready role sets for client users, as Role Profiles.

ERPNext spreads master data over separate roles (a System Manager alone cannot add a supplier or
an item price), so each client user gets one of these instead of a hand-picked list:

- Owner: everything, including users, modules and settings.
- Accounting Manager: everything in the books except users, modules and system settings: the
  chart of accounts, fiscal years and tax templates, earlier posting dates, accounting periods
  and stock counts, approvals, finalising BIR returns and the paper-check pack.
- Accountant (was Bookkeeper): records the business: invoices, bills, payments, journal entries,
  customers, suppliers, items, stock moves and BIR return drafts; reads every report. Cannot
  change the chart, post to an earlier date, close a period, approve or finalise a return.
- Staff (was Cashier): sales invoices, collections and stock issues at the counter; no bills,
  no journal entries, no suppliers.

ERPNext's Accounts User role, which collections need, also allows bills, journal entries and
suppliers. The Staff profile therefore carries a marker role, "Cashier", and cashier_limit
(hooks.has_permission) keeps a user who has it, and no wider role, to the counter.
The full matrix, as UAT checks it, is docs/uat/ROLE_MATRIX.md.
"""

import frappe
from frappe import _

OWNER = "Owner"
ACCOUNTING_MANAGER = "Accounting Manager"
ACCOUNTANT = "Accountant"
STAFF = "Staff"
ROLE_SETS = (OWNER, ACCOUNTING_MANAGER, ACCOUNTANT, STAFF)
# B79 renamed two role sets; the old names stay as aliases for older code and the rename patch
BOOKKEEPER = ACCOUNTANT
CASHIER = STAFF
RENAMED = {"Bookkeeper": ACCOUNTANT, "Cashier": STAFF}
CASHIER_ROLE = "Cashier"  # the counter marker role carried by the Staff set
# a cashier who also holds one of these is not limited
WIDER = {"System Manager", "Accounting Manager", "Accounts Manager", "Purchase User", "Purchase Manager"}
COUNTER_LIMITED = ("Purchase Invoice", "Purchase Order", "Purchase Receipt", "Journal Entry", "Supplier", "Payment Entry",
                   "PH Tax Return", "PH 2307 Issued", "PH Alphalist File")  # B79: the BIR returns too
# B82 hid these from Staff altogether; B94 (owner, 27 Nov 2026: "the staff is an accounting staff")
# lets Staff read the bills, journals, suppliers and BIR returns, without making or changing them.
# Only the approval set-up stays out of Staff's menus.
COUNTER_HIDDEN = ("PH Approval Chain", "PH Approval Request")
READ_ONLY = (None, "read", "report", "export", "print", "email", "select", "share")
# every role set may read the background ("prepared") reports it runs, such as Stock Balance (UAT LDG-198)
PREPARED = "Prepared Report User"

PROFILES = {
    OWNER: [
        "System Manager", "Accounting Manager", "Accounts Manager", "Accounts User", "Sales Manager", "Sales User", "Sales Master Manager",
        "Purchase Manager", "Purchase User", "Purchase Master Manager", "Stock Manager", "Stock User", "Item Manager",
        "Manufacturing Manager", "Manufacturing User", "Projects Manager", "Projects User", "Quality Manager", "Support Team",
        "Maintenance Manager", "Maintenance User", "Auditor", PREPARED,
    ],
    ACCOUNTING_MANAGER: [
        "Accounting Manager", "Accounts Manager", "Accounts User", "Sales Manager", "Sales User", "Sales Master Manager",
        "Purchase Manager", "Purchase User", "Purchase Master Manager", "Stock Manager", "Stock User", "Item Manager",
        "Projects User", "Auditor", PREPARED,
    ],
    ACCOUNTANT: [
        "Accounts User", "Sales User", "Sales Master Manager", "Purchase User", "Purchase Master Manager",
        "Stock User", "Item Manager", "Projects User", "Auditor", PREPARED,
    ],
    STAFF: [CASHIER_ROLE, "Sales User", "Accounts User", "Stock User", PREPARED],
}


def cashier_limit(doc, ptype=None, user=None, debug=False):
    """hooks.has_permission for COUNTER_LIMITED: Staff reads them but makes or changes none (B94),
    except a collection (Payment Entry of type Receive), which it makes."""
    roles = set(frappe.get_roles(user))
    if CASHIER_ROLE not in roles or roles & WIDER:
        return True
    doctype = doc if isinstance(doc, str) else doc.doctype
    if ptype in READ_ONLY:
        return True
    if doctype == "Payment Entry":
        return not isinstance(doc, str) and (doc.get("payment_type") or "Receive") == "Receive"
    return False


def counter_query(user=None, doctype=None):
    """hooks.permission_query_conditions for COUNTER_LIMITED. B94: Staff reads every list in full
    (cashier_limit keeps it from making or changing them)."""
    return ""


def extend_bootinfo(bootinfo):
    """B82: Staff's menus, search bar and sidebar leave out what it may not open: the hidden
    doctypes and every report but the counter's (UAT LDG-196)."""
    from ph_cas.hosting.tiers import is_provider

    bootinfo.ph_cas_user = {"provider_staff": is_provider()}
    if frappe.session.user in ("Guest", "Administrator") or not counter_limited():
        return
    from ph_cas.modules.api import prune_boot

    reports = set(frappe.get_all("Report", pluck="name")) - STAFF_REPORTS
    prune_boot(bootinfo, {"doctypes": set(COUNTER_HIDDEN), "reports": reports, "workspaces": set(), "sidebars": set()}, every_list=True)
    # B96 (UAT LDG-245): Staff reads these but is offered no Add, Save, Submit, Cancel, Amend,
    # Delete or Import for them (the server refuses those too, cashier_limit); a collection stays
    read_only = [d for d in COUNTER_LIMITED if d != "Payment Entry"]
    u = bootinfo.get("user") or {}
    for key in ("can_create", "can_write", "can_submit", "can_cancel", "can_delete", "can_import", "can_amend"):
        if isinstance(u.get(key), list):
            u[key] = [d for d in u[key] if d not in read_only]
    bootinfo.ph_cas_read_only = read_only


# B101 (LDG-170, owner 30 Nov 2026): the Owner keeps System Manager (users, modules, settings), but
# the framework's own admin areas show only to the provider (the Administrator and provider staff).
# B102 (LDG-254): the framework app's rail is an allow list, not a deny list, so areas the framework
# adds later (Studio, Flow) stay hidden too; its label is not "System tools"; no System Health in
# Help; no Flow chat launcher; the Studio and Flow doctypes leave the client's menus.
SYSTEM_AREAS = {"Build", "Website", "Workflow", "Automation", "Integrations", "System", "Studio", "Flow"}
CLIENT_FRAMEWORK_AREAS = {"Users", "Email", "Data"}
CLIENT_FRAMEWORK_TITLE = "Users and data"
PROVIDER_ONLY_PREFIXES = ("Studio ", "Flow ")
PROVIDER_ONLY_HELP = {"System Health", "Frappe Support"}


def _names(entry) -> set:
    if not isinstance(entry, dict):
        return set()
    return {entry.get("title"), entry.get("label"), entry.get("link_to"), entry.get("name")} - {None}


def _system_area(entry) -> bool:
    return bool(_names(entry) & SYSTEM_AREAS)


def _client_area(entry) -> bool:
    return bool(_names(entry) & CLIENT_FRAMEWORK_AREAS)


def _provider() -> bool:
    from ph_cas.hosting.tiers import is_provider

    return frappe.session.user == "Guest" or is_provider()


def hide_system_tools(bootinfo):
    """extend_bootinfo: for everyone but the provider, the framework app is off the apps screen,
    its rail shows only Users, Email and Data under the label "Users and data", other apps' rails
    lose the system areas, Help has no System Health, and Studio and Flow are not offered.

    B103 (LDG-258): the boot holds shared, cached objects (Navbar Settings is a Document, not a
    dict, and app data can be cached). Each part is copied before it is changed and put back as a
    plain value, so nothing cached is touched, and any error leaves the boot as it was: hiding a
    menu must never stop a page from loading."""
    try:
        if _provider():
            return
    except Exception:
        return
    for part in (_hide_apps, _hide_docks, _hide_help, _hide_doctypes):
        try:
            part(bootinfo)
        except Exception:
            frappe.log_error(title="Sentire Ledger: hide_system_tools", message=frappe.get_traceback())


def _plain(value):
    import copy

    if hasattr(value, "as_dict"):
        value = value.as_dict()
    return copy.deepcopy(value)


def _get(obj, key):
    return obj.get(key) if hasattr(obj, "get") else getattr(obj, key, None)


def _hide_apps(bootinfo):
    apps = bootinfo.get("app_data")
    if not isinstance(apps, list):
        return
    out = []
    for app in apps:
        app = _plain(app)
        if isinstance(app, dict) and app.get("app_name") == "frappe":
            app["on_apps_screen"] = 0
            app["app_title"] = _(CLIENT_FRAMEWORK_TITLE)
            if isinstance(app.get("dock"), list):
                app["dock"] = [e for e in app["dock"] if _client_area(e)]
        out.append(app)
    bootinfo["app_data"] = out


def _hide_docks(bootinfo):
    dock = bootinfo.get("dock")
    if not isinstance(dock, dict):
        return
    dock = _plain(dock)
    for app, entries in dock.items():
        if isinstance(entries, list):
            keep = _client_area if app == "frappe" else (lambda e: not _system_area(e))
            dock[app] = [e for e in entries if keep(e)]
    bootinfo["dock"] = dock


def _hide_help(bootinfo):
    nav = bootinfo.get("navbar_settings")
    if not nav:
        return
    nav = _plain(nav)
    items = nav.get("help_dropdown") if isinstance(nav, dict) else None
    if isinstance(items, list):
        nav["help_dropdown"] = [i for i in items if _get(i, "item_label") not in PROVIDER_ONLY_HELP]
    bootinfo["navbar_settings"] = nav


def _hide_doctypes(bootinfo):
    user = bootinfo.get("user")
    if not hasattr(user, "get"):
        return
    for key in ("can_read", "can_create", "can_write", "can_search", "can_get_report", "can_select"):
        if isinstance(user.get(key), list):
            user[key] = [d for d in user[key] if not str(d).startswith(PROVIDER_ONLY_PREFIXES)]
    # their sidebars stay in the boot, so a page reached by its address still renders


def strip_flow_launcher(response=None, request=None):
    """after_request: the framework adds the Flow chat launcher to the pages of anyone who may read
    Flow Session (every System Manager). Only the provider keeps it."""
    try:
        if response is None or getattr(response, "mimetype", "") != "text/html" or _provider():
            return
        html = response.get_data(as_text=True)
        if "flow_launcher.bundle" not in html:
            return
        import re

        response.set_data(re.sub(r'<script[^>]*flow_launcher\.bundle[^>]*></script>', "", html))
    except Exception:
        pass


def _rename_old_profiles():
    """B79: Bookkeeper -> Accountant, Cashier -> Staff. The users who hold them follow."""
    for old, new in RENAMED.items():
        if not frappe.db.exists("Role Profile", old):
            continue
        if frappe.db.exists("Role Profile", new):
            frappe.db.sql("update `tabUser Role Profile` set role_profile=%s where role_profile=%s", (new, old))
            frappe.db.delete("Has Role", {"parenttype": "Role Profile", "parent": old})
            frappe.db.delete("Role Profile", {"name": old})
        else:
            frappe.rename_doc("Role Profile", old, new, force=True, show_alert=False)
            frappe.db.set_value("Role Profile", new, "role_profile", new, update_modified=False)
        if frappe.db.has_column("User", "role_profile_name"):
            frappe.db.sql("update `tabUser` set role_profile_name=%s where role_profile_name=%s", (new, old))


# B84/B86 (owner, 21 Nov 2026): every role set may cancel an issued invoice, credit or debit note
# and a collection receipt. ERPNext gives Accounts User submit but not cancel on Sales Invoice.
CANCEL_RIGHTS = (("Sales Invoice", "Accounts User"), ("Payment Entry", "Accounts User"))


def grant_cancel():
    from frappe.permissions import add_permission, update_permission_property

    for doctype, role in CANCEL_RIGHTS:
        perms = frappe.get_all("Custom DocPerm", filters={"parent": doctype, "role": role, "permlevel": 0}, fields=["name", "cancel"])
        if not perms:
            std = frappe.get_all("DocPerm", filters={"parent": doctype, "role": role, "permlevel": 0}, fields=["cancel"])
            if std and std[0].cancel:
                continue
            if not std:
                add_permission(doctype, role, 0)
        if not perms or not perms[0].cancel:
            update_permission_property(doctype, role, 0, "cancel", 1, validate=False)
            frappe.clear_cache(doctype=doctype)


# B98 (UAT retest 7): the desk reads the accounting dimensions on load; ERPNext lets only the
# managers read them, so an Accountant saw "Insufficient Permission for Accounting Dimension".
# Every role set reads them (the dimensions are picked on entries); only managers change them.
READ_RIGHTS = (("Accounting Dimension", "Accounts User"),)


def grant_read():
    from frappe.permissions import add_permission

    for doctype, role in READ_RIGHTS:
        if not frappe.db.exists("DocType", doctype):
            continue
        if frappe.db.exists("Custom DocPerm", {"parent": doctype, "role": role, "permlevel": 0, "if_owner": 0}):
            continue
        if frappe.db.exists("DocPerm", {"parent": doctype, "role": role, "permlevel": 0, "read": 1}) \
                and not frappe.db.exists("Custom DocPerm", {"parent": doctype}):
            continue
        add_permission(doctype, role, 0)
        frappe.clear_cache(doctype=doctype)


def setup():
    """Idempotent. Written directly rather than through Role Profile.save, whose on_update queues a
    background job and locks the record until it runs (a second migrate then fails); the profile's
    users are brought up to date here instead."""
    if not frappe.db.exists("Role", CASHIER_ROLE):
        frappe.get_doc({"doctype": "Role", "role_name": CASHIER_ROLE, "desk_access": 1}).insert(ignore_permissions=True)
    _rename_old_profiles()
    grant_cancel()
    grant_read()
    for name, roles in PROFILES.items():
        roles = [r for r in roles if frappe.db.exists("Role", r)]
        if frappe.db.exists("Role Profile", name):
            have = frappe.get_all("Has Role", filters={"parenttype": "Role Profile", "parent": name}, pluck="role")
            if sorted(have) == sorted(roles):
                continue
            frappe.db.delete("Has Role", {"parenttype": "Role Profile", "parent": name})
        else:
            doc = frappe.new_doc("Role Profile")
            doc.role_profile = doc.name = name
            doc.db_insert()
        for i, r in enumerate(roles, 1):
            row = frappe.new_doc("Has Role")
            row.update({"parenttype": "Role Profile", "parentfield": "roles", "parent": name, "role": r, "idx": i})
            row.db_insert()
        frappe.clear_cache(doctype="Role Profile")
        for user in frappe.get_all("User Role Profile", filters={"role_profile": name}, pluck="parent"):
            u = frappe.get_doc("User", user)
            u.flags.ignore_permissions = True
            u.save()  # a save re-applies the profile's roles


def role_set(user: str | None = None) -> str:
    """B75/B79: the user's role set, for the home page and the counter view. A Role Profile on the
    user decides; without one, the roles do (a System Manager is an Owner)."""
    user = user or frappe.session.user
    profiles = frappe.get_all("User Role Profile", filters={"parent": user, "parenttype": "User"}, pluck="role_profile") if frappe.db.table_exists("User Role Profile") else []
    profiles = [RENAMED.get(p, p) for p in profiles]
    for p in ROLE_SETS:
        if p in profiles:
            return p
    roles = set(frappe.get_roles(user))
    if user == "Administrator" or "System Manager" in roles:
        return OWNER
    if "Accounting Manager" in roles:
        return ACCOUNTING_MANAGER
    if CASHIER_ROLE in roles and not roles & WIDER:
        return STAFF
    return ACCOUNTANT


# B79: Staff (the counter) runs the counter's reports only. The Accounts User role that
# collections need would otherwise open every accounting report, the financial statements included.
STAFF_REPORTS = {
    "PH Cash Position", "Sales Register", "Item-wise Sales Register", "Accounts Receivable", "Accounts Receivable Summary",
    "Stock Balance", "Stock Projected Qty",
}


def counter_limited(user: str | None = None) -> bool:
    roles = set(frappe.get_roles(user or frappe.session.user))
    return CASHIER_ROLE in roles and not roles & WIDER


def check_report(report_name: str):
    if counter_limited() and report_name not in STAFF_REPORTS:
        frappe.throw(frappe._("Staff users can open the counter's reports only. Ask an accountant for {0}.").format(report_name), frappe.PermissionError)


@frappe.whitelist()
@frappe.read_only()
def run_report(report_name: str, **kwargs):
    """Overrides frappe.desk.query_report.run (hooks.override_whitelisted_methods)."""
    from frappe.desk.query_report import run

    check_report(report_name)
    return run(report_name, **kwargs)


@frappe.whitelist()
def export_report():
    """Overrides frappe.desk.query_report.export_query."""
    from frappe.desk.query_report import export_query

    check_report(frappe.form_dict.get("report_name") or "")
    return export_query()


CHART_ROLES = {"System Manager", "Accounting Manager", "Accounts Manager"}


def chart_limit(doc, ptype=None, user=None, debug=False):
    """hooks.has_permission for Account and Cost Center: ERPNext lets Accounts User add and change
    accounts; in Ledger the chart belongs to the Owner and the Accounting Manager (B79)."""
    if ptype in (None, "read", "report", "export", "print", "email", "select", "share"):
        return True
    return bool(set(frappe.get_roles(user)) & CHART_ROLES)
