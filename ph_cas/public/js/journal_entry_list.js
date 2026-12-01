// B102 (full UAT rerun): a posted journal entry reads "Submitted", like every other posted document.
// The upstream list named the voucher type instead ("Opening Entry", "Journal Entry"), which reads as
// a status. The voucher type stays a column and a filter.
(function () {
	const base = frappe.listview_settings["Journal Entry"] || {};
	frappe.listview_settings["Journal Entry"] = Object.assign({}, base, {
		add_fields: Array.from(new Set([...(base.add_fields || []), "voucher_type", "reversal_of"])),
		get_indicator(doc) {
			if (doc.docstatus === 1) {
				if (doc.reversal_of && doc.voucher_type == "Exchange Rate Revaluation") {
					return [__("Reversal Of Exchange Rate Revaluation"), "blue"];
				}
				return [__("Submitted"), "blue", "docstatus,=,1"];
			}
		},
	});
})();
