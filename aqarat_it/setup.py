"""after_migrate: keep roles, module and base data in place after every `bench migrate`."""

import frappe


def after_migrate():
	from aqarat_it.install import ensure_all

	ensure_all()
	_refresh_warranty()
	print("✅ Aqarat IT Help Desk after_migrate complete")


def _refresh_warranty():
	from aqarat_it.tasks import refresh_contract_status, refresh_warranty_status

	try:
		refresh_warranty_status()
		refresh_contract_status()
	except Exception as e:  # noqa: BLE001 - the tables may not exist yet on a first install
		frappe.log_error(f"Aqarat IT refresh_warranty_status: {e}")
