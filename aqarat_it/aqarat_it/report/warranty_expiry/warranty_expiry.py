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
		{"label": _("Assigned to"), "fieldname": "assigned_to_name", "fieldtype": "Data", "width": 160},
		{"label": _("Supplier"), "fieldname": "vendor", "fieldtype": "Link", "options": "Service Vendor", "width": 160},
		{"label": _("Warranty expiry"), "fieldname": "warranty_expiry", "fieldtype": "Date", "width": 110},
		{"label": _("Days left"), "fieldname": "days_left", "fieldtype": "Int", "width": 90},
		{"label": _("Warranty"), "fieldname": "warranty_status", "fieldtype": "Data", "width": 110},
	]


def get_data(filters):
	within = cint(filters.get("within_days") or 90)
	values = {"limit_date": add_days(nowdate(), within)}
	extra = ""
	for key in ("company", "asset_category"):
		if filters.get(key):
			extra += f" and {key} = %({key})s"
			values[key] = filters[key]
	rows = frappe.db.sql(
		f"""select company, asset_tag, asset_name, asset_category, assigned_to_name, vendor, warranty_expiry, warranty_status
		from `tabDevice Asset` where warranty_expiry is not null and warranty_expiry <= %(limit_date)s
		and status not in ('Retired', 'Lost') {extra} order by warranty_expiry""", values, as_dict=True)
	for r in rows:
		r["days_left"] = date_diff(r.warranty_expiry, nowdate())
	return rows
