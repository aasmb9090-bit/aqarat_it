import frappe
from frappe import _
from frappe.model.document import Document


class DeviceTechnicalReport(Document):
	def validate(self):
		parts = 0
		for row in self.parts or []:
			row.amount = (row.quantity or 0) * (row.unit_cost or 0)
			parts += row.amount
		self.parts_cost = parts
		self.total_cost = parts + (self.labor_cost or 0)
		if self.report_type == "Decommission" and self.result != "Retired":
			self.result = "Retired"
		if not self.next_inspection_date and self.result != "Retired" and self.asset:
			days = frappe.db.get_value("Device Category", frappe.db.get_value("Device Asset", self.asset, "asset_category"), "inspection_interval_days")
			if days:
				self.next_inspection_date = frappe.utils.add_days(self.report_date, days)

	def on_update(self):
		"""The asset carries the outcome of its latest report."""
		latest = frappe.db.get_value("Device Technical Report", {"asset": self.asset}, ["name", "report_date"], order_by="report_date desc, creation desc", as_dict=True)
		if not latest or latest.name != self.name:
			return
		health = {"Healthy": "Good", "Needs Attention": "Needs Attention", "Faulty": "Faulty", "Retired": None}[self.result]
		values = {"health": health, "last_report_date": self.report_date, "next_inspection_date": self.next_inspection_date}
		status = frappe.db.get_value("Device Asset", self.asset, "status")
		if self.result == "Retired":
			values.update({"status": "Retired", "assigned_to": None, "device_username": None})
		elif self.result == "Faulty" and self.report_type in ("Repair", "Diagnostic") and status == "In Stock":
			values["status"] = "In Repair"
		elif self.result in ("Healthy", "Needs Attention") and status == "In Repair" and self.report_type == "Repair":
			values["status"] = "In Stock"
		for key in ("operating_system", "cpu", "ram_gb", "storage_gb"):
			if self.get(key):
				values[key] = self.get(key)
		frappe.db.set_value("Device Asset", self.asset, values)
