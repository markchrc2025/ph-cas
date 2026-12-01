// B102 (full UAT rerun): typing the Item Code no longer copies itself into an empty Item Name on a
// new item; the name is the user's to type. A name left empty still becomes the code on save.
frappe.ui.form.on("Item", {
	item_name(frm) {
		if (frm.doc.item_name && frm.doc.item_name !== frm.doc.item_code) frm._ph_name_typed = true;
	},
	item_code(frm) {
		if (frm.is_new() && !frm._ph_name_typed && frm.doc.item_name && frm.doc.item_name === frm.doc.item_code) {
			frm.doc.item_name = "";
			frm.refresh_field("item_name");
		}
	},
});
