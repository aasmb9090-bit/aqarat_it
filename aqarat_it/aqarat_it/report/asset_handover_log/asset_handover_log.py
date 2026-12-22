import frappe
from frappe import _
from frappe.utils import add_days, cint, date_diff, flt, nowdate, now_datetime


def execute(filters=None):
	filters = frappe._dict(filters or {})
	return get_columns(), get_data(filters)

def get_columns():
	return [
		{"label": _("Handover"), "fieldname": "name", "fieldtype": "Link", "options": "Asset Handover", "width": 150},
		{"label": _("Handover date"), "fieldname": "handover_date", "fieldtype": "Date", "width": 110},
		{"label": _("Handover type"), "fieldname": "handover_type", "fieldtype": "Data", "width": 100},
		{"label": _("Asset"), "fieldname": "asset", "fieldtype": "Link", "options": "Device Asset", "width": 110},
		{"label": _("Asset name"), "fieldname": "asset_name", "fieldtype": "Data", "width": 200},
		{"label": _("Employee"), "fieldname": "employee_name", "fieldtype": "Data", "width": 170},
		{"label": _("Department"), "fieldname": "department", "fieldtype": "Data", "width": 120},
		{"label": _("Condition"), "fieldname": "condition", "fieldtype": "Data", "width": 90},
		{"label": _("Accessories"), "fieldname": "accessories", "fieldtype": "Data", "width": 200},
		{"label": _("Handled by (IT)"), "fieldname": "delivered_by", "fieldtype": "Link", "options": "User", "width": 160},
	]


def get_data(filters):
	conditions, values = ["docstatus = 1"], {}
	if filters.get("from_date"):
		conditions.append("handover_date >= %(from_date)s")
		values["from_date"] = filters["from_date"]
	if filters.get("to_date"):
		conditions.append("handover_date <= %(to_date)s")
		values["to_date"] = filters["to_date"]
	for key in ("handover_type", "employee"):
		if filters.get(key):
			conditions.append(f"{key} = %({key})s")
			values[key] = filters[key]
	return frappe.db.sql(
		f"""select name, handover_date, handover_type, asset, asset_name, employee_name, department, `condition`, accessories, delivered_by
		from `tabAsset Handover` where {" and ".join(conditions)} order by handover_date desc, creation desc""", values, as_dict=True)
