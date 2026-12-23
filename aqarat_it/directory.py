"""Link to the ERPNext employee record of a user, when ERPNext is installed (the app works without it)."""

import frappe


def _has_employee():
	return bool(frappe.db.exists("DocType", "Employee"))


def employee_info(user):
	"""{employee_name, department, designation, company} of the active Employee whose user_id is the user, or {}."""
	if not user or not _has_employee():
		return {}
	row = frappe.db.get_value("Employee", {"user_id": user, "status": "Active"}, ["employee_name", "department", "designation", "company"], as_dict=True)
	if not row:
		return {}
	if row.department and frappe.db.exists("DocType", "Department"):
		row.department = frappe.db.get_value("Department", row.department, "department_name") or row.department
	return dict(row)


def employee_department(user):
	return employee_info(user).get("department")
