"""Record-level rules for employees (role Help Desk User): they see their own devices, handovers and the published FAQ.

IT staff (System Manager, IT Manager, IT Agent, IT Viewer) are not restricted here; DocType permissions apply as usual.
"""

import frappe

from aqarat_it.api.security import STAFF


def _staff(user):
	return user == "Administrator" or bool(set(frappe.get_roles(user)) & STAFF)


def device_query(user=None):
	user = user or frappe.session.user
	if _staff(user):
		return ""
	return "`tabDevice Asset`.assigned_to = {0}".format(frappe.db.escape(user))


def device_permission(doc, ptype=None, user=None):
	user = user or frappe.session.user
	if _staff(user):
		return None
	return None if doc.get("assigned_to") == user and ptype in (None, "read") else False


def handover_query(user=None):
	user = user or frappe.session.user
	if _staff(user):
		return ""
	return "`tabAsset Handover`.employee = {0} and `tabAsset Handover`.docstatus = 1".format(frappe.db.escape(user))


def handover_permission(doc, ptype=None, user=None):
	user = user or frappe.session.user
	if _staff(user):
		return None
	return None if doc.get("employee") == user and ptype in (None, "read") else False


def question_query(user=None):
	user = user or frappe.session.user
	if _staff(user):
		return ""
	return "`tabHelp Desk Question`.is_published = 1"
