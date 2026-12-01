// B82 (LDG-168, 187, 193, 206): a role that cannot add or change a record is told so on the
// form itself, before any typing, instead of meeting a refusal only when it saves.
frappe.ui.form.on("*", {
	refresh(frm) {
		const dt = frm.doctype;
		if (!dt || (frappe.boot.ph_cas_user || {}).provider_staff) return;
		const meta = frappe.get_meta(dt) || {};
		if (meta.issingle || meta.istable) return;
		let msg = null;
		if (frm.is_new() && !frappe.model.can_create(dt)) {
			msg = __("Your role cannot add new {0} records. Nothing here will be saved. Ask an Accounting Manager or the Owner.", [__(dt)]);
		} else if (!frm.is_new() && frm.doc.docstatus === 0 && !frappe.model.can_write(dt) && frm.perm && frm.perm[0] && !frm.perm[0].write) {
			msg = __("Your role can read this {0} but not change it.", [__(dt)]);
		}
		if (!msg) return;
		frm.set_intro(msg, "orange");
		if (frm.is_new()) {
			frm.disable_save();
			frm.page.clear_primary_action && frm.page.clear_primary_action();
		}
	},
});

// B102 (full UAT rerun): a page the role may not open says which document it is and leads back to
// Sentire Ledger, instead of a generic "not permitted to view this page".
(function () {
	const base = frappe.show_not_permitted;
	frappe.show_not_permitted = function (page_name) {
		try {
			const route = frappe.get_route() || [];
			let what = "";
			if (["List", "Form", "Tree", "Report"].includes(route[0]) && route[1]) what = __(route[1]);
			else if (page_name && page_name !== frappe.get_route_str()) what = page_name;
			else {
				const seg = (window.location.pathname.split("/").filter(Boolean).pop() || "").replace(/-/g, " ");
				what = seg ? __(seg.replace(/\b\w/g, (c) => c.toUpperCase())) : "";
			}
			const msg = what
				? __("Your role cannot open {0}. Ask an Accounting Manager or the Owner if you need it.", [frappe.utils.escape_html(what)])
				: __("Your role cannot open this page. Ask an Accounting Manager or the Owner if you need it.");
			frappe.show_message_page({
				page_name: page_name || frappe.get_route_str(),
				message: msg,
				img: "/assets/frappe/images/ui/bubble-tea-sorry.svg",
			});
		} catch (e) {
			base && base(page_name);
		}
	};
})();

// B104 (retest 10 look-out): opening a page the role may not use (for example /desk/ph-cas-settings)
// made the server answer "No permission for Page". Say which page it was, in plain words.
(function () {
	const base = frappe.msgprint;
	const page_title = () => {
		const seg = (window.location.pathname.split("/").filter(Boolean).pop() || "").replace(/-/g, " ");
		const map = { "ph cas settings": "Sentire Ledger Settings", "ph subscription": "Subscription" };
		return map[seg] || seg.replace(/\b\w/g, (c) => c.toUpperCase());
	};
	frappe.msgprint = function (msg, title, ...rest) {
		try {
			const text = typeof msg === "string" ? msg : msg && msg.message;
			if (text && /No permission for Page/i.test(text)) {
				const what = page_title();
				const nice = what
					? __("Your role cannot open {0}. Ask an Accounting Manager or the Owner if you need it.", [frappe.utils.escape_html(what)])
					: __("Your role cannot open this page. Ask an Accounting Manager or the Owner if you need it.");
				if (typeof msg === "string") msg = nice;
				else msg = Object.assign({}, msg, { message: nice });
			}
		} catch (e) {
			/* leave the message as it was */
		}
		return base.call(this, msg, title, ...rest);
	};
})();
