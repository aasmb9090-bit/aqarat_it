"""Departments are now chosen from the list 'Help Desk Department': add the departments that records already use."""

import frappe


def execute():
	from aqarat_it.directory import ensure_department

	for dt in ("Support Ticket", "Hardware Request", "Access Request", "Device Asset"):
		if not frappe.db.has_column(dt, "department"):
			continue
		for row in frappe.db.sql(f"select distinct department from `tab{dt}` where ifnull(department, '') != ''", as_dict=True):
			ensure_department(row.department)
