from frappe.model.document import Document


class PHModules(Document):
    def validate(self):
        from ph_cas.modules.api import check_addons

        check_addons(self)  # B108: CRM and Support are add-ons

    def on_update(self):
        from ph_cas.modules.api import after_change

        after_change(self)
        from ph_cas.home.progress import mark_modules_chosen

        mark_modules_chosen()  # B91: the checklist's 'Choose what you use'
