import frappe
from frappe import _
from frappe.model.document import Document


class DeviceAsset(Document):
	def validate(self):
		self.set_asset_tag()
		self.set_warranty_status()
		if self.department:
			from aqarat_it.directory import ensure_department

			ensure_department(self.department)
		if self.status == "Assigned" and not self.assigned_to and not self.device_username:
			frappe.throw(_("Choose who the device is assigned to, or change its status."))
		if self.status != "Assigned":
			self.assigned_to = None
			self.device_username = None
		elif self.assigned_to and not self.device_username:
			self.device_username = frappe.db.get_value("User", self.assigned_to, "username") or self.assigned_to.split("@")[0]
		if self.purchase_date and self.warranty_expiry and self.warranty_expiry < self.purchase_date:
			frappe.throw(_("Warranty expiry cannot be before the purchase date."))

	def set_asset_tag(self):
		"""Asset numbers are separate for every company: AQ-LTP-0001 of one company is not AD-LTP-0001 of another."""
		if self.asset_tag:
			self.asset_tag = self.asset_tag.strip()
			if frappe.db.exists("Device Asset", {"company": self.company, "asset_tag": self.asset_tag, "name": ["!=", self.name]}):
				frappe.throw(_("The asset number {0} is already used in {1}.").format(self.asset_tag, self.company))
			return
		from frappe.model.naming import getseries

		company = frappe.db.get_value("Help Desk Company", self.company, "short_code") or "AST"
		category = frappe.db.get_value("Device Category", self.asset_category, "tag_prefix") or "AST"
		key = "{0}-{1}-".format(company, category)
		self.sync_series(key)
		for _i in range(100):
			tag = key + getseries(key, 4)
			if not frappe.db.exists("Device Asset", {"company": self.company, "asset_tag": tag}):
				self.asset_tag = tag
				return
		frappe.throw(_("Could not find a free asset number."))

	def sync_series(self, key):
		"""Assets entered or imported with their own numbers (AQA-DSK-0051) move the counter, so the next automatic number is free."""
		top = frappe.db.sql(
			"""select max(cast(substring_index(asset_tag, '-', -1) as unsigned)) from `tabDevice Asset` where company = %s and asset_tag like %s""",
			(self.company, key + "%"))[0][0] or 0
		current = frappe.db.get_value("Series", key, "current", order_by=None)
		if current is None:
			frappe.db.sql("insert into `tabSeries` (name, current) values (%s, %s)", (key, top))
		elif current < top:
			frappe.db.set_value("Series", key, "current", top)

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
