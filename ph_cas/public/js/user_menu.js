// B106: the user menu (your initials) carries About, Get help and Your plan everywhere.
//
// On the apps screen the initials at the top right already list them (the navbar reads Navbar
// Settings' help rows). Inside the app the initials sit at the foot of the left rail, and the
// framework's menu there had only My Settings, Manage Dock, Reload and Logout, so Your plan was
// reachable only through the sidebar header's Help submenu. Now both menus list the same rows.
// The rows come from Navbar Settings, so their conditions still apply (System Health stays the
// provider's, B104).
(function () {
	function help_rows() {
		return ((frappe.boot.navbar_settings && frappe.boot.navbar_settings.help_dropdown) || [])
			.filter((row) => !row.hidden)
			.filter((row) => !(row.action || "").includes("frappe.ui.toolbar.show_shortcuts"))
			.filter((row) => {
				if (!row.condition) return true;
				try {
					return !!frappe.utils.eval(row.condition);
				} catch (e) {
					return false;
				}
			})
			.map((row) => {
				const item = { name: "ph-help-" + row.name, label: __(row.item_label), icon: row.icon || undefined };
				if (row.item_type === "Route") {
					const external = /^(?:[a-z][a-z0-9+.-]*:)?\/\//i.test(row.route || "");
					Object.assign(item, external ? { href: row.route, target: "_blank" } : { href: row.route });
				} else if (row.item_type === "Action") {
					item.onclick = () => frappe.utils.eval(row.action);
				}
				return item;
			});
	}

	function patch() {
		const Sidebar = frappe.ui && frappe.ui.Sidebar;
		if (!Sidebar || Sidebar.prototype.__ph_user_menu) return;
		const original = Sidebar.prototype.user_menu_options;
		if (!original) return;
		Sidebar.prototype.__ph_user_menu = true;
		Sidebar.prototype.user_menu_options = function () {
			const groups = original.apply(this, arguments);
			const rows = help_rows();
			if (!rows.length) return groups;
			// before the last group, which is Logout
			groups.splice(Math.max(groups.length - 1, 0), 0, { group: "", options: rows });
			return groups;
		};
	}

	patch();
})();
