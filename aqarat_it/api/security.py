"""Role gates for the whitelisted endpoints of the React app (/it-helpdesk).

Four access levels map onto Frappe roles, so they work in Desk and in the web app alike:

	Administrator          IT Manager                         everything, including Settings
	Limited Administrator  IT Supervisor + capability roles   only the areas whose capability was granted
	Technician             IT Agent                           works tickets, devices, handovers and technical reports
	User                   Help Desk User                     employees: submit requests, see their own records

Capability roles (granted to a Limited Administrator in Settings): tickets, assets, contracts, reports, users.
System Manager always has the Administrator level.
"""

import frappe
from frappe import _

ROLE_ADMIN = "IT Manager"
ROLE_LIMITED = "IT Supervisor"
ROLE_TECH = "IT Agent"
ROLE_USER = "Help Desk User"
ROLE_VIEWER = "IT Viewer"  # read-only legacy role, no longer offered in Settings

CAPABILITIES = {
	"tickets": "IT Tickets Admin",
	"assets": "IT Assets Admin",
	"contracts": "IT Contracts Admin",
	"reports": "IT Reports Viewer",
	"users": "IT Users Admin",
}
CAP_ROLES = frozenset(CAPABILITIES.values())
APP_ROLES = frozenset({ROLE_ADMIN, ROLE_LIMITED, ROLE_TECH, ROLE_USER, ROLE_VIEWER}) | CAP_ROLES

MANAGE = frozenset({"System Manager", ROLE_ADMIN})
LIMITED = frozenset({ROLE_LIMITED}) | CAP_ROLES
OPERATE = MANAGE | {ROLE_TECH, ROLE_LIMITED, CAPABILITIES["tickets"], CAPABILITIES["assets"], CAPABILITIES["contracts"]}
# IT staff: everyone who works the help desk (read-only viewers included).
STAFF = MANAGE | LIMITED | {ROLE_TECH, ROLE_VIEWER}
# Who may open the web app: IT staff and the employees who use the help desk.
VIEW = STAFF | {ROLE_USER}

LEVELS = {"none": 0, "user": 1, "technician": 2, "limited": 3, "administrator": 4}


def has_any_role(roles):
	if frappe.session.user == "Administrator":
		return True
	return bool(set(roles) & set(frappe.get_roles()))


def roles_of(user=None):
	return set(frappe.get_roles(user or frappe.session.user))


def level_of(user=None):
	"""The highest access level of the user: administrator, limited, technician, user or none."""
	user = user or frappe.session.user
	if user == "Administrator":
		return "administrator"
	roles = roles_of(user)
	if roles & MANAGE:
		return "administrator"
	if roles & LIMITED:
		return "limited"
	if ROLE_TECH in roles:
		return "technician"
	if roles & {ROLE_USER, ROLE_VIEWER}:
		return "user"
	return "none"


def level_number(user=None):
	return LEVELS[level_of(user)]


def capabilities_of(user=None):
	"""Capability keys of a Limited Administrator (empty for the other levels)."""
	roles = roles_of(user)
	return [key for key, role in CAPABILITIES.items() if role in roles]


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


def can_manage_users(user=None):
	return level_of(user) == "administrator" or CAPABILITIES["users"] in roles_of(user)
