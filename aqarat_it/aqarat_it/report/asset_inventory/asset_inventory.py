import frappe
from frappe import _
from frappe.utils import add_days, cint, date_diff, flt, nowdate, now_datetime


def execute(filters=None):
	filters = frappe._dict(filters or {})
	return get_columns(), get_data(filters)

def get_columns():
	return [
		{"label": _("Company"), "fieldname": "company", "fieldtype": "Link", "options": "Help Desk Company", "width": 170},
		{"label": _("Asset tag"), "fieldname": "asset_tag", "fieldtype": "Data", "width": 130},
		{"label": _("Asset name"), "fieldname": "asset_name", "fieldtype": "Data", "width": 200},
		{"label": _("Category"), "fieldname": "asset_category", "fieldtype": "Link", "options": "Device Category", "width": 130},
		{"label": _("Status"), "fieldname": "status", "fieldtype": "Data", "width": 100},
		{"label": _("Health"), "fieldname": "health", "fieldtype": "Data", "width": 120},
		{"label": _("Assigned to"), "fieldname": "assigned_to_name", "fieldtype": "Data", "width": 160},
		{"label": _("Username"), "fieldname": "device_username", "fieldtype": "Data", "width": 120},
		{"label": _("Department"), "fieldname": "department", "fieldtype": "Data", "width": 120},
		{"label": _("Brand"), "fieldname": "brand", "fieldtype": "Data", "width": 100},
		{"label": _("Model"), "fieldname": "model", "fieldtype": "Data", "width": 140},
		{"label": _("Serial number"), "fieldname": "serial_no", "fieldtype": "Data", "width": 140},
		{"label": _("Warranty expiry"), "fieldname": "warranty_expiry", "fieldtype": "Date", "width": 110},
		{"label": _("Warranty"), "fieldname": "warranty_status", "fieldtype": "Data", "width": 110},
		{"label": _("Purchase cost"), "fieldname": "purchase_cost", "fieldtype": "Currency", "width": 120},
	]


def get_data(filters):
	conditions, values = [], {}
	for key in ("company", "asset_category", "status", "department", "assigned_to"):
		if filters.get(key):
			conditions.append(f"{key} = %({key})s")
			values[key] = filters[key]
	where = ("where " + " and ".join(conditions)) if conditions else ""
	return frappe.db.sql(
		f"""select company, asset_tag, asset_name, asset_category, status, health, assigned_to_name, device_username, department, brand, model, serial_no,
		warranty_expiry, warranty_status, purchase_cost from `tabDevice Asset` {where} order by asset_category, asset_tag""",
		values, as_dict=True)
