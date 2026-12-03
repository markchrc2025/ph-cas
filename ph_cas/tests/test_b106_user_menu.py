"""B106: the user menu (your initials) lists About, Get help and Your plan inside the app too."""

import json
import os
import shutil
import subprocess
import unittest

import frappe
from frappe.tests import IntegrationTestCase

from ph_cas import branding

HERE = os.path.dirname(os.path.dirname(__file__))
JS = os.path.join(HERE, "public", "js", "user_menu.js")

# A stand-in for the desk: the framework's user menu, and Navbar Settings' help rows as the boot
# carries them. The System Health row has the provider-only condition (B104).
HARNESS = r"""
const fs = require("fs");
global.__ = (s) => s;
const rows = JSON.parse(process.argv[1]);
const provider = process.argv[2] === "1";
global.frappe = {
  boot: { navbar_settings: { help_dropdown: rows }, ph_cas_user: { provider_staff: provider } },
  utils: { eval: (code) => Function("return (" + code + ")")() },
  ui: { Sidebar: class { user_menu_options() {
    return [{ group: "", options: [{ name: "settings", label: "My Settings" }] },
            { group: "", options: [{ name: "logout", label: "Logout" }] }];
  } } },
};
eval(fs.readFileSync(process.argv[3], "utf8"));
eval(fs.readFileSync(process.argv[3], "utf8"));  // loaded twice: patched once
const groups = new frappe.ui.Sidebar().user_menu_options();
console.log(JSON.stringify(groups.map((g) => g.options.map((o) => o.label))));
"""


@unittest.skipUnless(shutil.which("node"), "node is not installed")
class TestB106UserMenu(IntegrationTestCase):
    def _menu(self, provider):
        branding._navbar_settings(branding.product_name())
        rows = [
            {k: r.get(k) for k in ("name", "item_label", "item_type", "route", "action", "condition", "hidden")}
            for r in frappe.get_single("Navbar Settings").help_dropdown
        ]
        out = subprocess.run(
            ["node", "-e", HARNESS, json.dumps(rows), "1" if provider else "0", JS],
            capture_output=True, text=True, check=True,
        )
        return json.loads(out.stdout)

    def test_client_menu_has_help_rows_before_logout(self):
        groups = self._menu(provider=False)
        self.assertEqual(groups[0], ["My Settings"])
        self.assertEqual(groups[-1], ["Logout"])
        self.assertEqual(len(groups), 3)
        help_rows = groups[1]
        for label in ("About", "Get help", "Your plan"):
            self.assertIn(label, help_rows)
        self.assertNotIn("System Health", help_rows)

    def test_provider_menu_also_lists_system_health(self):
        rows = [r.item_label for r in frappe.get_single("Navbar Settings").help_dropdown]
        groups = self._menu(provider=True)
        if "System Health" in rows:
            self.assertIn("System Health", groups[1])

    def test_script_is_loaded_on_every_desk_page(self):
        from ph_cas import hooks

        self.assertTrue(any("/js/user_menu.js" in p for p in hooks.app_include_js))
