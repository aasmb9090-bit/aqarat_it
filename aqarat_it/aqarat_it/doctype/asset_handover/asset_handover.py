import frappe
from frappe import _
from frappe.model.document import Document


class AssetHandover(Document):
	def validate(self):
		asset = frappe.get_doc("Device Asset", self.asset)
		if self.handover_type == "Issue":
			if asset.status != "In Stock":
				frappe.throw(_("{0} is {1}; only devices In Stock can be issued.").format(asset.name, _(asset.status)))
			if self.condition == "Damaged":
				frappe.throw(_("A damaged device cannot be issued. Record a technical report first."))
		else:
			if asset.status != "Assigned":
				frappe.throw(_("{0} is not assigned to anyone, so there is nothing to receive back.").format(asset.name))
			if asset.assigned_to and self.employee and asset.assigned_to != self.employee:
				frappe.throw(_("{0} is assigned to {1}, not to {2}.").format(asset.name, asset.assigned_to, self.employee))
		if not self.department:
			self.department = asset.department

	def before_submit(self):
		if self.handover_type == "Issue" and not self.acknowledged:
			frappe.throw(_("The employee must acknowledge receipt before the handover is submitted."))

	def on_submit(self):
		from aqarat_it.notify import handover_submitted

		handover_submitted(self)
		if self.handover_type == "Issue":
			username = frappe.db.get_value("User", self.employee, "username") or self.employee.split("@")[0]
			frappe.db.set_value("Device Asset", self.asset, {"status": "Assigned", "assigned_to": self.employee, "device_username": username, "department": self.department or None})
		else:
			status = "In Repair" if self.condition == "Damaged" else "In Stock"
			values = {"status": status, "assigned_to": None, "device_username": None}
			if self.condition == "Damaged":
				values["health"] = "Faulty"
			frappe.db.set_value("Device Asset", self.asset, values)

	def on_cancel(self):
		later = frappe.db.exists("Asset Handover", {"asset": self.asset, "docstatus": 1, "name": ["!=", self.name], "creation": [">", self.creation]})
		if later:
			frappe.throw(_("A later handover exists for this device. Cancel that one first."))
		if self.handover_type == "Issue":
			frappe.db.set_value("Device Asset", self.asset, {"status": "In Stock", "assigned_to": None, "device_username": None})
		else:
			username = frappe.db.get_value("User", self.employee, "username") or self.employee.split("@")[0]
			frappe.db.set_value("Device Asset", self.asset, {"status": "Assigned", "assigned_to": self.employee, "device_username": username})
