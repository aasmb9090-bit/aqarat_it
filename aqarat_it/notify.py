"""E-mail notifications of the help desk. A failed mail never blocks saving a record."""

import frappe
from frappe import _
from frappe.utils import get_url


def _settings():
	return frappe.get_cached_doc("Help Desk Settings")


def _link(route):
	return get_url("/it-helpdesk/" + route)


def _send(recipients, subject, message, reference):
	recipients = [r for r in dict.fromkeys(recipients or []) if r and "@" in r]
	if not recipients:
		return
	try:
		frappe.sendmail(recipients=recipients, subject=subject, message=message, reference_doctype=reference[0], reference_name=reference[1], delayed=True)
	except Exception:  # noqa: BLE001
		frappe.log_error(frappe.get_traceback(), "Aqarat IT notification")


def ticket_created(doc):
	s = _settings()
	if not s.notify_new_tickets:
		return
	to = [s.support_email, doc.assigned_to]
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
