"""A handover used to name one device in the field `asset` and its condition in `condition`. Devices are now rows of the
table `assets`: give every existing handover its row, and put the free-text departments into the list of departments."""

import frappe


def execute():
	if not frappe.db.exists("DocType", "Handover Asset"):
		return
	has_condition = frappe.db.has_column("Asset Handover", "condition")
	cols = "name, asset, department" + (", `condition`" if has_condition else "")
	for h in frappe.db.sql(f"select {cols} from `tabAsset Handover`", as_dict=True):
		if h.department and not frappe.db.exists("Help Desk Department", h.department):
			frappe.get_doc({"doctype": "Help Desk Department", "department_name": h.department}).insert(ignore_permissions=True)
		if not h.asset or frappe.db.exists("Handover Asset", {"parent": h.name, "parenttype": "Asset Handover"}):
			continue
		frappe.get_doc({
			"doctype": "Handover Asset", "parent": h.name, "parenttype": "Asset Handover", "parentfield": "assets", "idx": 1, "asset": h.asset,
			"asset_name": frappe.db.get_value("Device Asset", h.asset, "asset_name"), "serial_no": frappe.db.get_value("Device Asset", h.asset, "serial_no"),
			"condition": (h.get("condition") or "Good"),
		}).db_insert()
