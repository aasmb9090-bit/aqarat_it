import frappe
from frappe import _
from frappe.model.document import Document


class AssetHandover(Document):
	def validate(self):
		rows = self.assets or []
		if not rows:
			frappe.throw(_("Add at least one device."))
		seen = set()
		for row in rows:
			if row.asset in seen:
				frappe.throw(_("{0} is listed twice.").format(row.asset))
			seen.add(row.asset)
			row.condition = row.condition or "Good"
		first = frappe.get_doc("Device Asset", rows[0].asset)
		self.company = self.company or first.company
		for row in rows:
			company = first.company if row.asset == first.name else frappe.db.get_value("Device Asset", row.asset, "company")
			if company != self.company:
				frappe.throw(_("{0} belongs to {1}, not to {2}. A handover covers the devices of one company.").format(row.asset, company, self.company))
		if self.handover_type == "Return" and not self.employee:
			self.employee = first.assigned_to
		if not self.employee:
			frappe.throw(_("Choose the employee."))
		if self.send_to_custodian and not self.custodian:
			self.custodian = frappe.db.get_single_value("Help Desk Settings", "custody_officer")
			if not self.custodian:
				frappe.throw(_("Choose the custody officer, or set one in Help Desk Settings."))
		for row in rows:
			asset = first if row.asset == first.name else frappe.get_doc("Device Asset", row.asset)
			if self.handover_type == "Issue":
				if asset.status != "In Stock":
					frappe.throw(_("{0} is {1}; only devices In Stock can be issued.").format(asset.name, _(asset.status)))
				if row.condition == "Damaged":
					frappe.throw(_("A damaged device cannot be issued. Record a technical report first."))
			else:
				if asset.status != "Assigned":
					frappe.throw(_("{0} is not assigned to anyone, so there is nothing to receive back.").format(asset.name))
				if asset.assigned_to and self.employee and asset.assigned_to != self.employee:
					frappe.throw(_("{0} is assigned to {1}, not to {2}.").format(asset.name, asset.assigned_to, self.employee))
		self.asset = rows[0].asset
		self.asset_name = first.asset_name if len(rows) == 1 else "{0} (+{1})".format(first.asset_name, len(rows) - 1)
		if not self.department:
			from aqarat_it.directory import employee_department

			self.department = first.department or employee_department(self.employee)
		if self.department:
			from aqarat_it.directory import ensure_department

			ensure_department(self.department)

	def before_submit(self):
		if self.handover_type == "Issue" and not self.acknowledged:
			frappe.throw(_("The employee must acknowledge receipt before the handover is submitted."))

	def on_submit(self):
		from aqarat_it.notify import handover_submitted

		handover_submitted(self)
		username = frappe.db.get_value("User", self.employee, "username") or self.employee.split("@")[0]
		for row in self.assets:
			if self.handover_type == "Issue":
				frappe.db.set_value("Device Asset", row.asset, {"status": "Assigned", "assigned_to": self.employee, "device_username": username, "department": self.department or None})
			else:
				damaged = row.condition == "Damaged"
				values = {"status": "In Repair" if damaged else "In Stock", "assigned_to": None, "device_username": None}
				if damaged:
					values["health"] = "Faulty"
				frappe.db.set_value("Device Asset", row.asset, values)

	def on_cancel(self):
		for row in self.assets:
			later = frappe.db.sql(
				"""select h.name from `tabAsset Handover` h join `tabHandover Asset` c on c.parent = h.name
				where c.asset = %s and h.docstatus = 1 and h.name != %s and h.creation > %s limit 1""", (row.asset, self.name, self.creation))
			if later:
				frappe.throw(_("A later handover exists for {0}. Cancel that one first.").format(row.asset))
		username = frappe.db.get_value("User", self.employee, "username") or self.employee.split("@")[0]
		for row in self.assets:
			if self.handover_type == "Issue":
				frappe.db.set_value("Device Asset", row.asset, {"status": "In Stock", "assigned_to": None, "device_username": None})
			else:
				frappe.db.set_value("Device Asset", row.asset, {"status": "Assigned", "assigned_to": self.employee, "device_username": username})
