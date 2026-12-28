"""aqarat_it.app_api.settings - the Settings area of the web app.

Users are the ERPNext (Frappe) users: this module only decides which of the app's roles they hold. The four access
levels (administrator, limited administrator, technician, user) are plain Frappe roles, so what is set here also holds in
Desk. Administrators manage everything; a limited administrator with the 'users' capability manages the Users tab only,
and only for technicians and users.
"""

import json

import frappe
from frappe import _
from frappe.utils import cint

from aqarat_it import workflow
from aqarat_it.access import require_app
from aqarat_it.api.security import (
	APP_ROLES,
	CAPABILITIES,
	LEVELS,
	LIMITED,
	MANAGE,
	ROLE_ADMIN,
	ROLE_LIMITED,
	ROLE_TECH,
	ROLE_USER,
	can_manage_users,
	level_of,
	require_manage,
)
from aqarat_it.directory import employee_info, user_photos

GENERAL = ["support_email", "support_phone", "whatsapp", "working_hours", "location", "notice_en", "notice_ar", "custody_officer"]
NOTIFY_CHECKS = [
	"notify_new_tickets", "notify_requester", "notify_assignee", "notify_new_requests", "notify_handover",
	"digest_overdue_tickets", "digest_warranty", "digest_contracts", "sync_erpnext_departments",
]
DIGEST_OPTIONS = ("Administrators", "Administrators and limited administrators")
REPORT_ROLES = {"limited": "IT Reports Viewer", "technician": ROLE_TECH, "user": ROLE_USER}
ALWAYS_REPORT = ("System Manager", ROLE_ADMIN)


def _users_gate():
	require_app()
	if not can_manage_users():
		frappe.throw(_("You are not permitted to perform this action."), frappe.PermissionError)


def _manage_gate():
	require_app()
	require_manage()


def _level_from_roles(roles):
	roles = set(roles)
	if roles & MANAGE:
		return "administrator"
	if roles & LIMITED:
		return "limited"
	if ROLE_TECH in roles:
		return "technician"
	if roles & {ROLE_USER, "IT Viewer"}:
		return "user"
	return "none"


# ───────────────────────── overview ─────────────────────────
@frappe.whitelist()
def overview():
	"""What the Settings screen may show to this user."""
	require_app()
	admin = level_of() == "administrator"
	if not (admin or can_manage_users()):
		frappe.throw(_("You are not permitted to perform this action."), frappe.PermissionError)
	return {
		"admin": admin,
		"users": bool(can_manage_users()),
		"levels": list(LEVELS)[1:] if admin else ["user", "technician"],
		"capabilities": [{"key": k, "role": r} for k, r in CAPABILITIES.items()],
		"has_employee": bool(frappe.db.exists("DocType", "Employee")),
	}


# ───────────────────────── general and notifications ─────────────────────────
@frappe.whitelist()
def get_settings():
	_manage_gate()
	s = frappe.get_doc("Help Desk Settings")
	out = {k: s.get(k) or "" for k in GENERAL}
	out.update({k: cint(s.get(k)) for k in NOTIFY_CHECKS})
	out["digest_recipients"] = s.digest_recipients or DIGEST_OPTIONS[0]
	out["warranty_alert_days"] = cint(s.warranty_alert_days) or 60
	return out


@frappe.whitelist(methods=["POST"])
def save_settings(values):
	_manage_gate()
	values = json.loads(values) if isinstance(values, str) else (values or {})
	s = frappe.get_doc("Help Desk Settings")
	for k in GENERAL:
		if k in values:
			s.set(k, (values[k] or "").strip())
	for k in NOTIFY_CHECKS:
		if k in values:
			s.set(k, 1 if cint(values[k]) else 0)
	if values.get("digest_recipients") in DIGEST_OPTIONS:
		s.digest_recipients = values["digest_recipients"]
	if "warranty_alert_days" in values:
		days = cint(values["warranty_alert_days"])
		if days < 1 or days > 730:
			frappe.throw(_("Enter a number of days between 1 and 730."))
		s.warranty_alert_days = days
	s.flags.ignore_permissions = True
	s.save()
	return get_settings()


# ───────────────────────── users ─────────────────────────
def _sync_technician(user):
	"""The technicians list follows the Technician level."""
	from aqarat_it.directory import sync_technicians

	try:
		sync_technicians(user)
	except Exception:  # noqa: BLE001 - the profile is a convenience; the access change already succeeded
		frappe.log_error(frappe.get_traceback(), "Aqarat IT technician sync")


def _user_rows(names):
	if not names:
		return {}
	roles = {}
	for r in frappe.get_all("Has Role", filters={"parenttype": "User", "parent": ["in", names], "role": ["in", list(APP_ROLES | {"System Manager"})]}, fields=["parent", "role"], limit_page_length=0):
		roles.setdefault(r.parent, set()).add(r.role)
	return roles


def _shape(u, roles, photos=None):
	rs = roles.get(u.name, set())
	level = _level_from_roles(rs)
	return {
		"name": u.name,
		"full_name": u.full_name or u.name,
		"enabled": bool(u.enabled),
		"image": (photos or {}).get(u.name) or u.user_image,
		"level": level,
		"capabilities": [k for k, r in CAPABILITIES.items() if r in rs] if level == "limited" else [],
		"system_manager": "System Manager" in rs,
		"employee": employee_info(u.name),
	}


@frappe.whitelist()
def list_users(search=None, level=None, limit=200):
	_users_gate()
	filters = {"user_type": "System User", "name": ["not in", ["Administrator", "Guest"]]}
	or_filters = None
	term = (search or "").strip()
	if term:
		like = "%{0}%".format(term)
		or_filters = [["name", "like", like], ["full_name", "like", like]]
	users = frappe.get_all("User", filters=filters, or_filters=or_filters, fields=["name", "full_name", "enabled", "user_image"], order_by="full_name asc", limit_page_length=cint(limit) or 200)
	roles = _user_rows([u.name for u in users])
	photos = user_photos([u.name for u in users])
	rows = [_shape(u, roles, photos) for u in users]
	counts = {k: 0 for k in ("administrator", "limited", "technician", "user", "none")}
	for r in rows:
		counts[r["level"]] += 1
	if level:
		rows = [r for r in rows if r["level"] == level]
	return {"users": rows, "counts": counts}


def _check_target(target_level, new_level, user):
	"""Who may change whom. Administrators: anyone but themselves. Users admins: only technicians and users."""
	actor = level_of()
	if user == frappe.session.user:
		frappe.throw(_("You cannot change your own access level."))
	if actor != "administrator":
		if target_level in ("administrator", "limited") or new_level in ("administrator", "limited"):
			frappe.throw(_("Only an administrator can give or change administrator access."), frappe.PermissionError)


def _last_administrator(user):
	others = frappe.get_all("Has Role", filters={"parenttype": "User", "role": ["in", list(MANAGE)], "parent": ["not in", [user, "Administrator", "Guest"]]}, pluck="parent")
	return not any(frappe.db.get_value("User", u, "enabled") for u in set(others))


def _roles_for(level, caps):
	if level == "administrator":
		return {ROLE_ADMIN}
	if level == "limited":
		return {ROLE_LIMITED} | {CAPABILITIES[c] for c in (caps or []) if c in CAPABILITIES}
	if level == "technician":
		return {ROLE_TECH}
	if level == "user":
		return {ROLE_USER}
	return set()


def _apply_level(user, level, caps):
	if level not in ("administrator", "limited", "technician", "user", "none"):
		frappe.throw(_("Choose an access level."))
	doc = frappe.get_doc("User", user)
	current = {r.role for r in doc.roles}
	current_level = _level_from_roles(current)
	_check_target(current_level, level, user)
	if "System Manager" in current and level != "administrator":
		frappe.throw(_("{0} is a System Manager; change that account in ERPNext.").format(user))
	if current_level == "administrator" and level != "administrator" and ROLE_ADMIN in current and _last_administrator(user):
		frappe.throw(_("There must be at least one administrator."))
	wanted = _roles_for(level, caps if level == "limited" else [])
	if level == "limited" and frappe.session.user and level_of() != "administrator":
		frappe.throw(_("Only an administrator can give or change administrator access."), frappe.PermissionError)
	doc.set("roles", [r for r in doc.roles if r.role not in APP_ROLES])
	for role in sorted(wanted):
		doc.append("roles", {"role": role})
	doc.flags.ignore_permissions = True
	doc.save()
	frappe.clear_cache(user=user)
	_sync_technician(user)
	return doc


@frappe.whitelist(methods=["POST"])
def set_access(user, level, capabilities=None):
	_users_gate()
	caps = json.loads(capabilities) if isinstance(capabilities, str) else (capabilities or [])
	_apply_level(user, level, caps)
	roles = _user_rows([user])
	return _shape(frappe.get_doc("User", user), roles)


@frappe.whitelist(methods=["POST"])
def create_user(email, first_name, last_name=None, level="user", capabilities=None, send_welcome_email=0):
	_users_gate()
	email = (email or "").strip().lower()
	if not frappe.utils.validate_email_address(email):
		frappe.throw(_("Enter a valid e-mail address."))
	if not (first_name or "").strip():
		frappe.throw(_("First name is required."))
	caps = json.loads(capabilities) if isinstance(capabilities, str) else (capabilities or [])
	if frappe.db.exists("User", email):
		frappe.throw(_("{0} already has an ERPNext account. Find the user in the list and give access there.").format(email))
	if level_of() != "administrator" and level in ("administrator", "limited"):
		frappe.throw(_("Only an administrator can give or change administrator access."), frappe.PermissionError)
	user = frappe.get_doc({"doctype": "User", "email": email, "first_name": first_name.strip(), "last_name": (last_name or "").strip(), "enabled": 1,
		"user_type": "System User", "send_welcome_email": 1 if cint(send_welcome_email) else 0})
	user.flags.ignore_permissions = True
	user.insert()
	if level != "none":
		doc = frappe.get_doc("User", email)
		doc.set("roles", [r for r in doc.roles if r.role not in APP_ROLES])
		for role in sorted(_roles_for(level, caps if level == "limited" else [])):
			doc.append("roles", {"role": role})
		doc.flags.ignore_permissions = True
		doc.save()
		_sync_technician(email)
	return _shape(frappe.get_doc("User", email), _user_rows([email]))


@frappe.whitelist(methods=["POST"])
def set_enabled(user, enabled):
	_users_gate()
	if user == frappe.session.user:
		frappe.throw(_("You cannot disable your own account."))
	level = _level_from_roles({r.role for r in frappe.get_doc("User", user).roles})
	_check_target(level, level, user)
	if not cint(enabled) and level == "administrator" and _last_administrator(user):
		frappe.throw(_("There must be at least one administrator."))
	frappe.db.set_value("User", user, "enabled", 1 if cint(enabled) else 0)
	frappe.clear_cache(user=user)
	_sync_technician(user)
	return {"name": user, "enabled": bool(cint(enabled))}


def _employee_candidates():
	"""Enabled system users without any help desk role; with ERPNext, only those linked to an active Employee."""
	users = frappe.get_all("User", filters={"enabled": 1, "user_type": "System User", "name": ["not in", ["Administrator", "Guest"]]}, pluck="name", limit_page_length=0)
	roles = _user_rows(users)
	free = [u for u in users if not (roles.get(u, set()) & (APP_ROLES | {"System Manager"}))]
	if frappe.db.exists("DocType", "Employee"):
		linked = set(frappe.get_all("Employee", filters={"status": "Active", "user_id": ["in", free or [""]]}, pluck="user_id", limit_page_length=0))
		free = [u for u in free if u in linked]
	return free


@frappe.whitelist(methods=["POST"])
def grant_employees(dry_run=1):
	"""Give the User level to every ERPNext user (linked to an active employee) that has no help desk access yet."""
	_users_gate()
	free = _employee_candidates()
	if cint(dry_run):
		return {"count": len(free), "sample": free[:5]}
	for u in free:
		frappe.get_doc({"doctype": "Has Role", "parent": u, "parenttype": "User", "parentfield": "roles", "role": ROLE_USER}).insert(ignore_permissions=True)
		frappe.clear_cache(user=u)
	frappe.db.commit()
	return {"count": len(free), "sample": []}


# ───────────────────────── workflow ─────────────────────────
def _workflow_payload(doctype):
	meta = frappe.get_meta(doctype)
	settings = frappe.get_doc("Help Desk Settings")
	return {
		"doctype": doctype,
		"statuses": workflow.statuses_of(doctype),
		"prompt_fields": [{"fieldname": f, "label": meta.get_field(f).label} for f in workflow.PROMPT_FIELDS[doctype] if meta.get_field(f)],
		"rules": [
			{
				"from_status": [x for x in (r.from_status or "").split(",") if x], "action_label": r.action_label, "to_status": r.to_status, "min_level": r.min_level,
				"assign_to_me": cint(r.assign_to_me), "prompt_field": r.prompt_field or "", "prompt_required": cint(r.prompt_required),
				"is_primary": cint(r.is_primary), "tone": r.tone or "default", "enabled": cint(r.enabled),
			}
			for r in settings.workflow_rules
			if r.applies_to == doctype
		],
	}


@frappe.whitelist()
def get_workflow():
	_manage_gate()
	return {"workflows": [_workflow_payload(dt) for dt in workflow.DOCTYPES], "levels": list(workflow.LEVEL_NAMES)}


@frappe.whitelist(methods=["POST"])
def save_workflow(doctype, rules):
	_manage_gate()
	if doctype not in workflow.DOCTYPES:
		frappe.throw(_("This change is not allowed."), frappe.PermissionError)
	rules = json.loads(rules) if isinstance(rules, str) else (rules or [])
	statuses = set(workflow.statuses_of(doctype))
	allowed_prompts = set(workflow.PROMPT_FIELDS[doctype])
	clean = []
	for r in rules:
		label = (r.get("action_label") or "").strip()
		frm = [x for x in (r.get("from_status") or []) if x in statuses]
		if not label:
			frappe.throw(_("Every rule needs a button name."))
		if not frm:
			frappe.throw(_("Rule '{0}': choose at least one status to start from.").format(label))
		if r.get("to_status") not in statuses:
			frappe.throw(_("Rule '{0}': choose the status it leads to.").format(label))
		level = r.get("min_level")
		if level not in workflow.LEVEL_NAMES:
			frappe.throw(_("Rule '{0}': choose an access level.").format(label))
		prompt = r.get("prompt_field") or ""
		if prompt and prompt not in allowed_prompts:
			frappe.throw(_("Rule '{0}': this field cannot be asked for.").format(label))
		clean.append({"applies_to": doctype, "from_status": ",".join(frm), "action_label": label, "to_status": r["to_status"], "min_level": level,
			"assign_to_me": 1 if cint(r.get("assign_to_me")) else 0, "prompt_field": prompt, "prompt_required": 1 if cint(r.get("prompt_required")) and prompt else 0,
			"is_primary": 1 if cint(r.get("is_primary")) else 0, "tone": "danger" if r.get("tone") == "danger" else "default", "enabled": 1 if cint(r.get("enabled", 1)) else 0})
	s = frappe.get_doc("Help Desk Settings")
	s.set("workflow_rules", [r for r in s.workflow_rules if r.applies_to != doctype])
	for c in clean:
		s.append("workflow_rules", c)
	s.workflow_initialised = 1
	s.flags.ignore_permissions = True
	s.save()
	return _workflow_payload(doctype)


@frappe.whitelist(methods=["POST"])
def reset_workflow(doctype):
	_manage_gate()
	if doctype not in workflow.DOCTYPES:
		frappe.throw(_("This change is not allowed."), frappe.PermissionError)
	workflow.seed(doctype)
	return _workflow_payload(doctype)


# ───────────────────────── report access ─────────────────────────
def _reports():
	return frappe.get_all("Report", filters={"module": "Aqarat IT"}, fields=["name", "ref_doctype", "disabled"], order_by="name asc", limit_page_length=0)


@frappe.whitelist()
def get_report_access():
	_manage_gate()
	out = []
	for r in _reports():
		roles = set(frappe.get_all("Has Role", filters={"parenttype": "Report", "parent": r.name}, pluck="role"))
		out.append({"name": r.name, "ref_doctype": r.ref_doctype, "disabled": bool(r.disabled), "limited": REPORT_ROLES["limited"] in roles,
			"technician": REPORT_ROLES["technician"] in roles, "user": REPORT_ROLES["user"] in roles})
	return {"reports": out}


def apply_report_access(report=None):
	"""Write the roles chosen in Settings onto the Report records (run after every migration, which may reset them)."""
	s = frappe.get_doc("Help Desk Settings")
	grouped = {}
	for row in s.get("report_access") or []:
		if not report or row.report == report:
			grouped.setdefault(row.report, set()).add(row.role)
	for name, roles in grouped.items():
		if not frappe.db.exists("Report", name):
			continue
		roles = set(roles) | set(ALWAYS_REPORT)
		frappe.db.delete("Has Role", {"parenttype": "Report", "parent": name})
		for role in sorted(roles):
			frappe.get_doc({"doctype": "Has Role", "parent": name, "parenttype": "Report", "parentfield": "roles", "role": role}).insert(ignore_permissions=True)
		frappe.clear_document_cache("Report", name)


@frappe.whitelist(methods=["POST"])
def save_report_access(report, limited=0, technician=0, user=0, disabled=0):
	_manage_gate()
	if report not in {r.name for r in _reports()}:
		frappe.throw(_("This change is not allowed."), frappe.PermissionError)
	chosen = {k for k, v in (("limited", limited), ("technician", technician), ("user", user)) if cint(v)}
	s = frappe.get_doc("Help Desk Settings")
	s.set("report_access", [r for r in s.report_access if r.report != report])
	for role in [ROLE_ADMIN] + [REPORT_ROLES[k] for k in sorted(chosen)]:
		s.append("report_access", {"report": report, "role": role})
	s.flags.ignore_permissions = True
	s.save()
	apply_report_access(report)
	frappe.db.set_value("Report", report, "disabled", 1 if cint(disabled) else 0)
	return get_report_access()
