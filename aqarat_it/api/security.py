"""Role gates for the whitelisted endpoints of the React app (/it-helpdesk).

The role names are the ones the DocTypes' permission tables use (see install.ROLES).
"""

import frappe
from frappe import _

MANAGE = frozenset({"System Manager", "IT Manager"})
OPERATE = MANAGE | {"IT Agent"}
# IT staff: everyone who works the help desk (read-only viewers included).
STAFF = OPERATE | {"IT Viewer"}
# Who may open the web app: IT staff and the employees who use the help desk.
VIEW = STAFF | {"Help Desk User"}


def has_any_role(roles):
	if frappe.session.user == "Administrator":
		return True
	return bool(set(roles) & set(frappe.get_roles()))


def is_staff():
	return has_any_role(STAFF)


def require(roles, message=None):
	if not has_any_role(roles):
		frappe.throw(message or _("You are not permitted to perform this action."), frappe.PermissionError)


def require_manage():
	require(MANAGE)


def require_operate():
	require(OPERATE)


def require_view():
	require(VIEW)
