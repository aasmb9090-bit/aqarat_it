import frappe
from frappe import _
from frappe.utils import add_days, cint, date_diff, flt, nowdate, now_datetime


def execute(filters=None):
	filters = frappe._dict(filters or {})
	return get_columns(), get_data(filters)

def get_columns():
	return [
		{"label": _("Report"), "fieldname": "name", "fieldtype": "Link", "options": "Device Technical Report", "width": 150},
		{"label": _("Report date"), "fieldname": "report_date", "fieldtype": "Date", "width": 110},
		{"label": _("Asset"), "fieldname": "asset", "fieldtype": "Link", "options": "Device Asset", "width": 110},
		{"label": _("Asset name"), "fieldname": "asset_name", "fieldtype": "Data", "width": 190},
		{"label": _("Company"), "fieldname": "company", "fieldtype": "Link", "options": "Help Desk Company", "width": 170},
		{"label": _("Report type"), "fieldname": "report_type", "fieldtype": "Data", "width": 110},
		{"label": _("Result"), "fieldname": "result", "fieldtype": "Data", "width": 120},
		{"label": _("Technician"), "fieldname": "technician", "fieldtype": "Link", "options": "User", "width": 160},
		{"label": _("Disk health"), "fieldname": "disk_health_pct", "fieldtype": "Percent", "width": 100},
		{"label": _("Battery health"), "fieldname": "battery_health_pct", "fieldtype": "Percent", "width": 110},
		{"label": _("Antivirus"), "fieldname": "antivirus_status", "fieldtype": "Data", "width": 100},
		{"label": _("Downtime (hours)"), "fieldname": "downtime_hours", "fieldtype": "Float", "width": 120},
		{"label": _("Total cost"), "fieldname": "total_cost", "fieldtype": "Currency", "width": 120},
	]


def get_data(filters):
	conditions, values = ["1=1"], {}
	if filters.get("from_date"):
		conditions.append("report_date >= %(from_date)s")
		values["from_date"] = filters["from_date"]
	if filters.get("to_date"):
		conditions.append("report_date <= %(to_date)s")
		values["to_date"] = filters["to_date"]
	for key in ("company", "report_type", "result", "asset"):
		if filters.get(key):
			conditions.append(f"{key} = %({key})s")
			values[key] = filters[key]
	return frappe.db.sql(
		f"""select name, report_date, asset, asset_name, company, report_type, result, technician, disk_health_pct, battery_health_pct,
		antivirus_status, downtime_hours, total_cost from `tabDevice Technical Report` where {" and ".join(conditions)}
		order by report_date desc, creation desc""", values, as_dict=True)
