"""The departments are the company's list (base_data.DEPARTMENTS), no longer a copy of every ERPNext department.

Adds the list, merges the two obvious duplicates into it and removes the departments nothing uses. A department that a
record still uses stays; rename or merge it in Desk (Help Desk Department) when you are ready.
"""

import frappe

RENAMES = {"IT": "إدارة تقنية المعلومات", "قانوني": "الإدارة القانونية"}


def execute():
	from aqarat_it import base_data

	base_data.load()
	for old, new in RENAMES.items():
		if frappe.db.exists("Help Desk Department", old) and frappe.db.exists("Help Desk Department", new):
			frappe.rename_doc("Help Desk Department", old, new, merge=True, force=True)
	keep = set(base_data.DEPARTMENTS)
	for name in frappe.get_all("Help Desk Department", pluck="name", limit_page_length=0):
		if name in keep:
			continue
		frappe.db.savepoint("dept")
		try:
			frappe.delete_doc("Help Desk Department", name, ignore_permissions=True)
		except frappe.LinkExistsError:
			frappe.db.rollback(save_point="dept")
	frappe.db.commit()
