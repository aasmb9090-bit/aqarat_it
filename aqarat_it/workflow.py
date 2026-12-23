"""Configurable workflow of tickets (inquiries) and of hardware / access requests.

The rules live in Help Desk Settings (table "Workflow Rule", edited in Settings > Workflow of the web app):
a rule says: from which statuses, which button, to which status, and from which access level. Rules do two things:
  - they become the buttons on the detail page (workflow_actions), and
  - they are enforced whenever the status changes, in Desk and in the web app alike (enforce).
A DocType without enabled rules is not restricted. Administrators are never blocked.
"""

import frappe
from frappe import _

from aqarat_it.api.security import LEVELS, level_number

DOCTYPES = ("Support Ticket", "Hardware Request", "Access Request")
LEVEL_NAMES = {"Technician": 2, "Limited Administrator": 3, "Administrator": 4}
# Fields a rule's button may ask for before changing the status.
PROMPT_FIELDS = {
	"Support Ticket": ["resolution"],
	"Hardware Request": ["decision_notes", "fulfilled_asset"],
	"Access Request": ["decision_notes"],
}

# (applies_to, from statuses, button, to status, min level, assign to me, prompt field, prompt required, primary, tone)
DEFAULT_RULES = [
	("Support Ticket", "Open,In Progress,Waiting for User", "Assign to me", "In Progress", "Technician", 1, "", 0, 1, "default"),
	("Support Ticket", "Open,In Progress", "Waiting for the user", "Waiting for User", "Technician", 0, "", 0, 0, "default"),
	("Support Ticket", "Open,In Progress,Waiting for User", "Resolve", "Resolved", "Technician", 0, "resolution", 1, 1, "default"),
	("Support Ticket", "Resolved", "Close", "Closed", "Technician", 0, "", 0, 0, "default"),
	("Support Ticket", "Resolved,Closed", "Reopen", "In Progress", "Technician", 0, "", 0, 0, "default"),
	("Hardware Request", "Pending", "Approve", "Approved", "Limited Administrator", 0, "", 0, 1, "default"),
	("Hardware Request", "Pending,Approved", "Reject", "Rejected", "Limited Administrator", 0, "decision_notes", 1, 0, "danger"),
	("Hardware Request", "Approved", "Mark as fulfilled", "Fulfilled", "Technician", 0, "fulfilled_asset", 0, 1, "default"),
	("Hardware Request", "Pending", "Cancel request", "Cancelled", "Technician", 0, "", 0, 0, "default"),
	("Access Request", "Pending", "Approve", "Approved", "Limited Administrator", 0, "", 0, 1, "default"),
	("Access Request", "Pending,Approved", "Reject", "Rejected", "Limited Administrator", 0, "decision_notes", 1, 0, "danger"),
	("Access Request", "Approved", "Mark as completed", "Completed", "Technician", 0, "", 0, 1, "default"),
]


def statuses_of(doctype):
	df = frappe.get_meta(doctype).get_field("status")
	return [o for o in (df.options or "").split("\n") if o]


def _split(value):
	return [v.strip() for v in (value or "").split(",") if v.strip()]


def rules_for(doctype):
	settings = frappe.get_cached_doc("Help Desk Settings")
	return [r for r in settings.get("workflow_rules") or [] if r.applies_to == doctype and r.enabled]


def seed(doctype=None, force=False):
	"""Add the default rules (once for a new site; or again for one DocType when reset)."""
	settings = frappe.get_doc("Help Desk Settings")
	if doctype:
		settings.set("workflow_rules", [r for r in settings.workflow_rules if r.applies_to != doctype])
	elif settings.workflow_initialised and not force:
		return
	for a, frm, label, to, level, assign, prompt, req, primary, tone in DEFAULT_RULES:
		if doctype and a != doctype:
			continue
		settings.append("workflow_rules", {"applies_to": a, "from_status": frm, "action_label": label, "to_status": to, "min_level": level,
			"assign_to_me": assign, "prompt_field": prompt, "prompt_required": req, "is_primary": primary, "tone": tone, "enabled": 1})
	settings.workflow_initialised = 1
	settings.flags.ignore_permissions = True
	settings.save()
	frappe.db.commit()


def enforce(doc):
	"""Called from the controllers' validate: a status change must match an enabled rule the user may use."""
	if doc.is_new() or frappe.flags.in_demo or frappe.flags.in_install or frappe.flags.in_patch:
		return
	before = doc.get_doc_before_save()
	if not before or before.status == doc.status:
		return
	rules = rules_for(doc.doctype)
	if not rules or level_number() >= LEVELS["administrator"]:
		return
	level = level_number()
	for r in rules:
		if before.status in _split(r.from_status) and r.to_status == doc.status and level >= LEVEL_NAMES.get(r.min_level, 2):
			return
	frappe.throw(_("The workflow does not allow changing the status from {0} to {1} for your access level.").format(_(before.status), _(doc.status)))


def workflow_actions(spec, doc):
	"""Registry-style action definitions built from the rules, for the buttons of the detail page."""
	if doc.doctype not in DOCTYPES:
		return []
	level = level_number()
	meta = frappe.get_meta(doc.doctype)
	out = []
	for r in rules_for(doc.doctype):
		if doc.get("status") not in _split(r.from_status) or level < LEVEL_NAMES.get(r.min_level, 2):
			continue
		values = {"status": r.to_status}
		params = []
		if r.assign_to_me:
			values["assigned_to"] = "{user}"
		if r.prompt_field and meta.get_field(r.prompt_field):
			df = meta.get_field(r.prompt_field)
			ptype = "Link" if df.fieldtype == "Link" else ("Data" if df.fieldtype == "Data" else "Small Text")
			params.append({"name": r.prompt_field, "label": df.label, "type": ptype, "reqd": 1 if r.prompt_required else 0, **({"options": df.options} if ptype == "Link" else {})})
			values[r.prompt_field] = "{%s}" % r.prompt_field
		out.append({"key": "wf-" + r.name, "label": r.action_label, "staff": True, "primary": bool(r.is_primary), "tone": r.tone or "default",
			"set": values, "params": params, "when": {"status": _split(r.from_status)}, "message": "Status updated"})
	return out
