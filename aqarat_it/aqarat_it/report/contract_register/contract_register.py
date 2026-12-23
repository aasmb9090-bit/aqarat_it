import frappe
from frappe import _
from frappe.utils import add_days, cint, date_diff, flt, nowdate, now_datetime


def execute(filters=None):
	filters = frappe._dict(filters or {})
	return get_columns(), get_data(filters)

def get_columns():
	return [
		{"label": _("Contract"), "fieldname": "name", "fieldtype": "Link", "options": "Service Contract", "width": 150},
		{"label": _("Contract title"), "fieldname": "contract_title", "fieldtype": "Data", "width": 220},
		{"label": _("Vendor"), "fieldname": "vendor", "fieldtype": "Link", "options": "Service Vendor", "width": 170},
		{"label": _("Contract type"), "fieldname": "contract_type", "fieldtype": "Data", "width": 160},
		{"label": _("Contract number"), "fieldname": "contract_no", "fieldtype": "Data", "width": 120},
		{"label": _("Status"), "fieldname": "status", "fieldtype": "Data", "width": 110},
		{"label": _("Start date"), "fieldname": "start_date", "fieldtype": "Date", "width": 100},
		{"label": _("End date"), "fieldname": "end_date", "fieldtype": "Date", "width": 100},
		{"label": _("Days left"), "fieldname": "days_left", "fieldtype": "Int", "width": 90},
		{"label": _("Billing cycle"), "fieldname": "billing_cycle", "fieldtype": "Data", "width": 110},
		{"label": _("Contract value"), "fieldname": "contract_value", "fieldtype": "Currency", "width": 130},
	]


def get_data(filters):
	conditions, values = ["1=1"], {}
	for key in ("status", "vendor", "contract_type"):
		if filters.get(key):
			conditions.append(f"{key} = %({key})s")
			values[key] = filters[key]
	if filters.get("ending_within_days"):
		conditions.append("end_date between %(today)s and %(limit)s and status not in ('Terminated', 'Renewed')")
		values.update({"today": nowdate(), "limit": add_days(nowdate(), cint(filters["ending_within_days"]))})
	rows = frappe.db.sql(
		f"""select name, contract_title, vendor, contract_type, contract_no, status, start_date, end_date, billing_cycle, contract_value
		from `tabService Contract` where {" and ".join(conditions)} order by end_date""", values, as_dict=True)
	for r in rows:
		r["days_left"] = date_diff(r.end_date, nowdate()) if r.end_date else None
	return rows
