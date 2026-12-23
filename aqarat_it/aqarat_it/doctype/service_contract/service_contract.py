import frappe
from frappe import _
from frappe.model.document import Document


class ServiceContract(Document):
	def validate(self):
		if self.start_date and self.end_date and self.end_date < self.start_date:
			frappe.throw(_("The end date cannot be before the start date."))
		seen = set()
		for row in self.assets or []:
			if row.asset in seen:
				frappe.throw(_("{0} is listed twice.").format(row.asset))
			seen.add(row.asset)
		self.set_status()

	def set_status(self):
		"""Draft, Terminated and Renewed are set by hand; the others follow the calendar."""
		if self.status in ("Draft", "Terminated", "Renewed") or not self.end_date:
			return
		today = frappe.utils.getdate(frappe.utils.nowdate())
		if frappe.utils.getdate(self.end_date) < today:
			self.status = "Expired"
		elif frappe.utils.getdate(self.end_date) <= frappe.utils.add_days(today, self.renewal_notice_days or 60):
			self.status = "Expiring Soon"
		else:
			self.status = "Active"

	def on_update(self):
		if self.renewed_from and self.status in ("Active", "Expiring Soon"):
			if frappe.db.get_value("Service Contract", self.renewed_from, "status") in ("Active", "Expiring Soon", "Expired"):
				frappe.db.set_value("Service Contract", self.renewed_from, "status", "Renewed")
