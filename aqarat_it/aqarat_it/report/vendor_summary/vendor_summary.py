import frappe
from frappe import _
from frappe.utils import add_days, cint, date_diff, flt, nowdate, now_datetime


def execute(filters=None):
	filters = frappe._dict(filters or {})
	return get_columns(), get_data(filters)

def get_columns():
	return [
		{"label": _("Vendor"), "fieldname": "vendor_name", "fieldtype": "Link", "options": "Service Vendor", "width": 200},
		{"label": _("Vendor type"), "fieldname": "vendor_type", "fieldtype": "Data", "width": 170},
		{"label": _("Status"), "fieldname": "status", "fieldtype": "Data", "width": 100},
		{"label": _("Contact person"), "fieldname": "contact_person", "fieldtype": "Data", "width": 150},
		{"label": _("Phone"), "fieldname": "phone", "fieldtype": "Data", "width": 120},
		{"label": _("Contracts"), "fieldname": "contracts", "fieldtype": "Int", "width": 90},
		{"label": _("Active contracts"), "fieldname": "active_contracts", "fieldtype": "Int", "width": 120},
		{"label": _("Active contract value"), "fieldname": "active_value", "fieldtype": "Currency", "width": 150},
		{"label": _("Assets"), "fieldname": "assets", "fieldtype": "Int", "width": 80},
	]


def get_data(filters):
	extra, values = "", {}
	if filters.get("vendor_type"):
		extra = " where v.vendor_type = %(vendor_type)s"
		values["vendor_type"] = filters["vendor_type"]
	return frappe.db.sql(
		f"""select v.vendor_name, v.vendor_type, v.status, v.contact_person, v.phone,
		(select count(*) from `tabService Contract` c where c.vendor = v.name) as contracts,
		(select count(*) from `tabService Contract` c where c.vendor = v.name and c.status in ('Active', 'Expiring Soon')) as active_contracts,
		(select ifnull(sum(c.contract_value), 0) from `tabService Contract` c where c.vendor = v.name and c.status in ('Active', 'Expiring Soon')) as active_value,
		(select count(*) from `tabDevice Asset` a where a.vendor = v.name) as assets
		from `tabService Vendor` v{extra} order by v.vendor_name""", values, as_dict=True)
