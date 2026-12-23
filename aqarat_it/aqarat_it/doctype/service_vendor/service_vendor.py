import frappe
from frappe import _
from frappe.model.document import Document


class ServiceVendor(Document):
	def on_trash(self):
		for dt, field in (("Service Contract", "vendor"), ("Device Asset", "vendor")):
			if frappe.db.exists(dt, {field: self.name}):
				frappe.throw(_("{0} is used by {1} records and cannot be deleted. Mark it Inactive instead.").format(self.name, _(dt)))
