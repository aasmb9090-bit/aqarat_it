import frappe
from frappe import _
from frappe.model.document import Document


class ServiceVendor(Document):
	def validate(self):
		if self.iban:
			self.iban = "".join(self.iban.split()).upper()
			if self.iban.startswith("SA") and len(self.iban) != 24:
				frappe.throw(_("A Saudi IBAN has 24 characters (SA + 22 digits)."))
		total = unpaid = 0
		for row in self.invoices or []:
			if row.due_date and row.invoice_date and row.due_date < row.invoice_date:
				frappe.throw(_("The due date of invoice {0} is before its date.").format(row.invoice_no))
			total += row.amount or 0
			if row.status != "Paid":
				unpaid += row.amount or 0
		self.total_invoiced = total
		self.total_unpaid = unpaid

	def on_trash(self):
		for dt, field in (("Service Contract", "vendor"), ("Device Asset", "vendor")):
			if frappe.db.exists(dt, {field: self.name}):
				frappe.throw(_("{0} is used by {1} records and cannot be deleted. Mark it Inactive instead.").format(self.name, _(dt)))
