"""Devices used to keep the supplier as free text. Create a vendor for each distinct supplier and link the devices."""

import frappe


def execute():
	if not (frappe.db.has_column("Device Asset", "supplier") and frappe.db.has_column("Device Asset", "vendor")):
		return
	rows = frappe.db.sql("select name, supplier from `tabDevice Asset` where ifnull(supplier, '') != '' and ifnull(vendor, '') = ''", as_dict=True)
	for r in rows:
		name = r.supplier.strip()
		if not frappe.db.exists("Service Vendor", name):
			frappe.get_doc({"doctype": "Service Vendor", "vendor_name": name, "vendor_type": "Hardware Supplier", "status": "Active"}).insert(ignore_permissions=True)
		frappe.db.set_value("Device Asset", r.name, "vendor", name, update_modified=False)
