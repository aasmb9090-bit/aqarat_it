"""E-mail notifications of the help desk. A failed mail never blocks saving a record."""

import frappe
from frappe import _
from frappe.utils import get_url


def _settings():
	return frappe.get_cached_doc("Help Desk Settings")


def _link(route):
	return get_url("/it-helpdesk/" + route)


def _send(recipients, subject, message, reference, attachments=None):
	recipients = [r for r in dict.fromkeys(recipients or []) if r and "@" in r]
	if not recipients:
		return
	try:
		frappe.sendmail(recipients=recipients, subject=subject, message=message, reference_doctype=reference[0], reference_name=reference[1], attachments=attachments, delayed=True)
	except Exception:  # noqa: BLE001
		frappe.log_error(frappe.get_traceback(), "Aqarat IT notification")


def ticket_created(doc):
	s = _settings()
	if not s.notify_new_tickets:
		return
	to = [s.support_email] + ([doc.assigned_to] if s.notify_assignee else [])
	_send(
		to,
		"[{0}] {1}".format(doc.name, doc.subject),
		"<p>{0}: <b>{1}</b></p><p>{2}: {3}<br>{4}: {5}</p><p><a href='{6}'>{7}</a></p>".format(
			_("New ticket"), frappe.utils.escape_html(doc.subject), _("Requester"), frappe.utils.escape_html(doc.requester_name or doc.requester or ""),
			_("Priority"), _(doc.priority or ""), _link("tickets/" + doc.name), _("Open the ticket"),
		),
		(doc.doctype, doc.name),
	)


def ticket_status_changed(doc):
	s = _settings()
	if not s.notify_requester or not doc.requester:
		return
	_send(
		[doc.requester],
		"[{0}] {1}: {2}".format(doc.name, _("Status"), _(doc.status)),
		"<p>{0} <b>{1}</b> — {2}: <b>{3}</b></p>{4}<p><a href='{5}'>{6}</a></p>".format(
			_("Your ticket"), frappe.utils.escape_html(doc.subject), _("status"), _(doc.status),
			("<p>" + (doc.resolution or "") + "</p>") if doc.status in ("Resolved", "Closed") else "", _link("tickets/" + doc.name), _("Open the ticket"),
		),
		(doc.doctype, doc.name),
	)


def request_decided(doc, label):
	s = _settings()
	if not s.notify_requester or not doc.requester:
		return
	route = "hardware-requests/" if doc.doctype == "Hardware Request" else "access-requests/"
	_send(
		[doc.requester],
		"[{0}] {1}: {2}".format(doc.name, label, _(doc.status)),
		"<p>{0} (<b>{1}</b>) — {2}: <b>{3}</b></p>{4}<p><a href='{5}'>{6}</a></p>".format(
			label, frappe.utils.escape_html(doc.get("item_description") or doc.get("system_name") or doc.name), _("status"), _(doc.status),
			("<p>" + frappe.utils.escape_html(doc.decision_notes) + "</p>") if doc.decision_notes else "", _link(route + doc.name), _("Open the request"),
		),
		(doc.doctype, doc.name),
	)


def users_with_roles(roles):
	"""E-mail addresses of the enabled users that hold any of the roles."""
	names = frappe.get_all("Has Role", filters={"role": ["in", list(roles)], "parenttype": "User"}, pluck="parent")
	return [u for u in dict.fromkeys(names) if u not in ("Administrator", "Guest") and frappe.db.get_value("User", u, "enabled")]


def ticket_assigned(doc):
	s = _settings()
	if not s.notify_assignee or doc.assigned_to == frappe.session.user:
		return
	_send(
		[doc.assigned_to],
		"[{0}] {1}".format(doc.name, _("A ticket was assigned to you")),
		"<p>{0}: <b>{1}</b></p><p>{2}: {3}</p><p><a href='{4}'>{5}</a></p>".format(
			_("Ticket"), frappe.utils.escape_html(doc.subject), _("Priority"), _(doc.priority or ""), _link("tickets/" + doc.name), _("Open the ticket"),
		),
		(doc.doctype, doc.name),
	)


def request_created(doc, label):
	"""A new hardware / access request: the administrators are the ones who approve."""
	s = _settings()
	if not s.notify_new_requests:
		return
	route = "hardware-requests/" if doc.doctype == "Hardware Request" else "access-requests/"
	_send(
		users_with_roles({"IT Manager", "IT Supervisor", "IT Tickets Admin"}) + [s.support_email],
		"[{0}] {1}".format(doc.name, _("New request")),
		"<p>{0} (<b>{1}</b>) — {2}: {3}</p><p><a href='{4}'>{5}</a></p>".format(
			label, frappe.utils.escape_html(doc.get("item_description") or doc.get("system_name") or doc.name), _("Requester"),
			frappe.utils.escape_html(doc.requester_name or doc.requester or ""), _link(route + doc.name), _("Open the request"),
		),
		(doc.doctype, doc.name),
	)


def handover_submitted(doc):
	"""On submit: the recipient and/or the custody officer get the handover with the receipt attached, as the form's ticks say."""
	to = []
	if doc.send_to_recipient and doc.employee:
		to.append(doc.employee)
	if doc.send_to_custodian and doc.custodian:
		to.append(doc.custodian)
	if not to:
		return
	devices = "".join("<li>{0} — {1} ({2})</li>".format(
		frappe.utils.escape_html(r.asset_name or r.asset), frappe.utils.escape_html(r.serial_no or "-"), _(r.condition or "Good")) for r in doc.assets)
	body = "<p>{0}: <b>{1}</b> — {2}: <b>{3}</b></p><p>{4}: {5}</p><ul>{6}</ul>{7}<p><a href='{8}'>{9}</a></p>".format(
		_("Handover type"), _(doc.handover_type), _("Employee"), frappe.utils.escape_html(doc.employee_name or doc.employee),
		_("Department"), frappe.utils.escape_html(doc.department or "-"), devices,
		("<p>" + frappe.utils.escape_html(doc.accessories) + "</p>") if doc.accessories else "", _link("handovers/" + doc.name), _("Open the handover"),
	)
	subject = "[{0}] {1}".format(doc.name, _("Device handover receipt"))
	attachments = None
	if frappe.db.exists("Print Format", "Aqarat IT - Handover Receipt"):
		attachments = [{"print_format_attachment": 1, "doctype": doc.doctype, "name": doc.name, "print_format": "Aqarat IT - Handover Receipt", "lang": frappe.local.lang}]
	_send(to, subject, body, (doc.doctype, doc.name), attachments)
