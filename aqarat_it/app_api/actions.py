"""aqarat_it.app_api.actions - small whitelisted state changes used by registry actions."""

import frappe
from frappe import _

from aqarat_it.access import require_app
from aqarat_it.api.security import require_operate
from aqarat_it.app_api.common import get_doc_checked

# (doctype, field) pairs a registry action may set, and the values it may set them to.
STATUS_FIELDS = {
	("Support Ticket", "status"): {"Open", "In Progress", "Waiting for User", "Resolved", "Closed"},
	("Hardware Request", "status"): {"Pending", "Approved", "Rejected", "Fulfilled", "Cancelled"},
	("Access Request", "status"): {"Pending", "Approved", "Rejected", "Completed", "Cancelled"},
	("Device Asset", "status"): {"In Stock", "Assigned", "In Repair", "Retired", "Lost"},
}


@frappe.whitelist(methods=["POST"])
def set_status(doctype, name, field, value):
	require_app()
	require_operate()
	allowed = STATUS_FIELDS.get((doctype, field))
	if allowed is None or value not in allowed:
		frappe.throw(_("This change is not allowed."), frappe.PermissionError)
	doc = get_doc_checked(doctype, name, "write")
	doc.set(field, value)
	doc.save()
	return {"name": name}
