// PH Modules (Settings > Modules): picking an industry offers its starting set (ph_cas.modules)
frappe.ui.form.on("PH Modules", {
	// B108: CRM and Support are add-ons (Sentire Helpdesk or Sentire Projects); only the
	// provider switches them. The server refuses anyone else (ph_cas.modules.api.check_addons).
	refresh(frm) {
		const provider = !!(frappe.boot.ph_cas_user && frappe.boot.ph_cas_user.provider_staff);
		["module_crm", "module_support"].forEach((f) => frm.set_df_property(f, "read_only", provider ? 0 : 1));
	},
	industry(frm) {
		if (!frm.doc.industry) return;
		frappe.confirm(
			__("Switch on the modules for {0}? The other optional modules are switched off. You can change any switch afterwards.", [
				__(frm.doc.industry),
			]),
			() =>
				frappe
					.call({ method: "ph_cas.modules.api.apply_preset", args: { industry: frm.doc.industry }, freeze: true })
					.then(() => {
						frappe.show_alert({ message: __("Modules updated. Reloading the menus..."), indicator: "green" });
						setTimeout(() => window.location.reload(), 900);
					})
		);
	},
	after_save() {
		frappe.show_alert({ message: __("Modules updated. Reloading the menus..."), indicator: "green" });
		setTimeout(() => window.location.reload(), 900);
	},
});
