import frappe
from frappe import _
from frappe.utils import add_days, cint, date_diff, flt, nowdate, now_datetime


def execute(filters=None):
	filters = frappe._dict(filters or {})
	return get_columns(), get_data(filters)

def get_columns():
	return [
		{"label": _("Asset"), "fieldname": "asset", "fieldtype": "Link", "options": "Device Asset", "width": 110},
		{"label": _("Asset name"), "fieldname": "asset_name", "fieldtype": "Data", "width": 200},
		{"label": _("Category"), "fieldname": "asset_category", "fieldtype": "Link", "options": "Device Category", "width": 130},
		{"label": _("Reports"), "fieldname": "reports", "fieldtype": "Int", "width": 80},
		{"label": _("Parts cost"), "fieldname": "parts_cost", "fieldtype": "Currency", "width": 110},
		{"label": _("Labour cost"), "fieldname": "labor_cost", "fieldtype": "Currency", "width": 110},
		{"label": _("Total cost"), "fieldname": "total_cost", "fieldtype": "Currency", "width": 120},
		{"label": _("Downtime (hours)"), "fieldname": "downtime_hours", "fieldtype": "Float", "width": 120},
		{"label": _("Purchase cost"), "fieldname": "purchase_cost", "fieldtype": "Currency", "width": 120},
		{"label": _("Cost vs purchase (%)"), "fieldname": "ratio", "fieldtype": "Percent", "width": 130},
	]


def get_data(filters):
	conditions, values = ["1=1"], {}
	if filters.get("from_date"):
		conditions.append("r.report_date >= %(from_date)s")
		values["from_date"] = filters["from_date"]
	if filters.get("to_date"):
		conditions.append("r.report_date <= %(to_date)s")
		values["to_date"] = filters["to_date"]
	if filters.get("asset_category"):
		conditions.append("a.asset_category = %(asset_category)s")
		values["asset_category"] = filters["asset_category"]
	if filters.get("company"):
		conditions.append("a.company = %(company)s")
		values["company"] = filters["company"]
	rows = frappe.db.sql(
		f"""select r.asset, a.asset_name, a.asset_category, count(r.name) as reports, sum(r.parts_cost) as parts_cost,
		sum(r.labor_cost) as labor_cost, sum(r.total_cost) as total_cost, sum(r.downtime_hours) as downtime_hours, a.purchase_cost
		from `tabDevice Technical Report` r join `tabDevice Asset` a on a.name = r.asset where {" and ".join(conditions)}
		group by r.asset order by total_cost desc""", values, as_dict=True)
	for r in rows:
		r["ratio"] = flt(r.total_cost) * 100 / flt(r.purchase_cost) if flt(r.purchase_cost) else 0
	return rows
