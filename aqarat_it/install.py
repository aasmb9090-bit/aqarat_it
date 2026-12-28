"""Aqarat IT Help Desk - post-install and post-migrate setup (roles, module, pickers' read access, base data)."""

import frappe

ROLES = [
	# (role, desk access)
	("IT Manager", 1),  # Administrator
	("IT Supervisor", 1),  # Limited Administrator (base role; the capability roles below say what they may manage)
	("IT Tickets Admin", 1),
	("IT Assets Admin", 1),
	("IT Contracts Admin", 1),
	("IT Reports Viewer", 1),
	("IT Users Admin", 1),
	("IT Agent", 1),  # Technician
	("IT Viewer", 1),  # read-only, kept for existing sites
	("Help Desk User", 0),  # User (employee)
]

# Doctypes the staff pickers read on behalf of the IT roles.
STAFF_READ = ["User", "Currency"]
MODULE = "Aqarat IT"


def after_install():
	ensure_all()
	print("✅ Aqarat IT Help Desk installed")


def ensure_all():
	_create_roles()
	_ensure_module_def()
	ensure_staff_permissions()
	from aqarat_it import base_data

	base_data.load()
	_sync_departments()
	_sync_technicians()
	_seed_settings()
	frappe.db.commit()
	frappe.clear_cache()


def ensure_roles():
	"""Roles first: reports, workspaces and DocTypes of the app refer to them while they are synced."""
	try:
		_create_roles()
	except Exception as e:  # noqa: BLE001
		print("Aqarat IT: roles not created yet:", e)


def _create_roles():
	for role_name, desk_access in ROLES:
		if frappe.db.exists("Role", role_name):
			frappe.db.set_value("Role", role_name, {"is_custom": 0, "desk_access": desk_access})
		else:
			frappe.get_doc({"doctype": "Role", "role_name": role_name, "desk_access": desk_access, "is_custom": 0}).insert(ignore_permissions=True)
	frappe.db.commit()


def _ensure_module_def():
	if not frappe.db.exists("Module Def", MODULE):
		frappe.get_doc({"doctype": "Module Def", "module_name": MODULE, "app_name": "aqarat_it"}).insert(ignore_permissions=True)
	else:
		frappe.db.set_value("Module Def", MODULE, {"app_name": "aqarat_it", "custom": 0})
	try:
		frappe.db.sql("DELETE FROM `tabBlock Module` WHERE module = %s", MODULE)
	except Exception:  # noqa: BLE001
		pass
	frappe.db.commit()


def ensure_staff_permissions():
	"""IT staff read the Frappe data their pickers show. Added as Custom DocPerm rows; existing ones are left alone."""
	from frappe.permissions import add_permission, update_permission_property

	for role in ("IT Manager", "IT Supervisor", "IT Tickets Admin", "IT Assets Admin", "IT Contracts Admin", "IT Reports Viewer", "IT Users Admin", "IT Agent", "IT Viewer"):
		for doctype in STAFF_READ:
			if not frappe.db.exists("DocType", doctype):
				continue
			if not frappe.db.exists("Custom DocPerm", {"parent": doctype, "role": role, "permlevel": 0}) and not frappe.db.exists(
				"DocPerm", {"parent": doctype, "role": role, "permlevel": 0}
			):
				add_permission(doctype, role, 0)
				update_permission_property(doctype, role, 0, "read", 1)
	frappe.db.commit()


def _sync_departments():
	from aqarat_it.directory import sync_departments

	try:
		if frappe.db.get_single_value("Help Desk Settings", "sync_erpnext_departments"):
			sync_departments()
	except Exception as e:  # noqa: BLE001 - optional: ERPNext departments
		frappe.log_error(frappe.get_traceback(), "Aqarat IT department sync")
		print("Aqarat IT: departments not synced:", e)


def _sync_technicians():
	from aqarat_it.directory import sync_technicians

	try:
		sync_technicians()
	except Exception as e:  # noqa: BLE001
		frappe.log_error(frappe.get_traceback(), "Aqarat IT technician sync")
		print("Aqarat IT: technicians not synced:", e)


def _seed_settings():
	"""Default workflow rules (once) and the report access chosen in Settings."""
	from aqarat_it import workflow
	from aqarat_it.app_api.settings import apply_report_access

	try:
		workflow.seed()
		apply_report_access()
	except Exception as e:  # noqa: BLE001 - never block a migration on optional settings
		frappe.log_error(frappe.get_traceback(), "Aqarat IT settings seed")
		print("Aqarat IT: settings not seeded:", e)
