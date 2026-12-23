"""Who may open the IT Help Desk web app (/it-helpdesk).

The app stores nothing of its own beyond the DocTypes: record access stays what the DocType permission tables
and the site's User Permissions say, in the web app exactly as in Desk.
"""

import frappe
from frappe import _

from aqarat_it.api.security import MANAGE, STAFF, VIEW, can_manage_users, has_any_role


def has_app_permission():
	return has_any_role(VIEW)


def is_staff():
	return has_any_role(STAFF)


def can_settings():
	"""Settings: administrators, and limited administrators holding the 'users' capability (Users tab only)."""
	return bool(can_manage_users())


def is_manager():
	return has_any_role(MANAGE)


def require_app():
	"""First line of every whitelisted function of the web app."""
	if not has_app_permission():
		frappe.throw(_("You do not have access to the IT Help Desk."), frappe.PermissionError)
