import frappe
from frappe import _
from frappe.model.document import Document


class DeviceAsset(Document):
	def validate(self):
		self.set_warranty_status()
		if self.department:
			from aqarat_it.directory import ensure_department

			ensure_department(self.department)
		if self.status == "Assigned" and not self.assigned_to:
			frappe.throw(_("Choose who the device is assigned to, or change its status."))
		if self.status != "Assigned":
			self.assigned_to = None
			self.device_username = None
		elif self.assigned_to and not self.device_username:
			self.device_username = frappe.db.get_value("User", self.assigned_to, "username") or self.assigned_to.split("@")[0]
		if self.purchase_date and self.warranty_expiry and self.warranty_expiry < self.purchase_date:
			frappe.throw(_("Warranty expiry cannot be before the purchase date."))

	def set_warranty_status(self):
		from frappe.utils import add_days, getdate, nowdate

		if not self.warranty_expiry:
			self.warranty_status = None
		elif getdate(self.warranty_expiry) < getdate(nowdate()):
			self.warranty_status = "Expired"
		elif getdate(self.warranty_expiry) <= getdate(add_days(nowdate(), 60)):
			self.warranty_status = "Expiring Soon"
		else:
			self.warranty_status = "Active"

	def on_trash(self):
		for dt in ("Handover Asset", "Device Technical Report", "Support Ticket"):
			if frappe.db.exists(dt, {"asset": self.name}):
				frappe.throw(_("{0} is used by {1} records and cannot be deleted. Retire it instead.").format(self.name, _(dt)))
