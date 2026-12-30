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
		{"label": _("Company"), "fieldname": "company", "fieldtype": "Link", "options": "Help Desk Company", "width": 170},
		{"label": _("Handover type"), "fieldname": "handover_type", "fieldtype": "Data", "width": 100},
		{"label": _("Asset"), "fieldname": "asset", "fieldtype": "Link", "options": "Device Asset", "width": 110},
		{"label": _("Asset name"), "fieldname": "asset_name", "fieldtype": "Data", "width": 200},
		{"label": _("Employee"), "fieldname": "employee_name", "fieldtype": "Data", "width": 170},
		{"label": _("Department"), "fieldname": "department", "fieldtype": "Link", "options": "Help Desk Department", "width": 130},
		{"label": _("Condition"), "fieldname": "condition", "fieldtype": "Data", "width": 90},
		{"label": _("Accessories"), "fieldname": "accessories", "fieldtype": "Data", "width": 200},
		{"label": _("Handled by (IT)"), "fieldname": "delivered_by", "fieldtype": "Link", "options": "User", "width": 160},
	]


def get_data(filters):
	conditions, values = ["h.docstatus = 1"], {}
	if filters.get("from_date"):
		conditions.append("h.handover_date >= %(from_date)s")
		values["from_date"] = filters["from_date"]
	if filters.get("to_date"):
		conditions.append("h.handover_date <= %(to_date)s")
		values["to_date"] = filters["to_date"]
	for key in ("company", "handover_type", "employee"):
		if filters.get(key):
			conditions.append(f"h.{key} = %({key})s")
			values[key] = filters[key]
	return frappe.db.sql(
		f"""select h.name, h.handover_date, h.handover_type, h.company, c.asset, c.asset_name, h.employee_name, h.department, c.`condition`, h.accessories, h.delivered_by
		from `tabAsset Handover` h join `tabHandover Asset` c on c.parent = h.name where {" and ".join(conditions)}
		order by h.handover_date desc, h.creation desc, c.idx""", values, as_dict=True)
