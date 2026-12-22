"""Scheduled jobs."""

import frappe
from frappe import _
from frappe.utils import add_days, nowdate


def refresh_warranty_status():
	"""Daily: warranty status follows the calendar (Active -> Expiring Soon -> Expired)."""
	soon = add_days(nowdate(), 60)
	today = nowdate()
	frappe.db.sql("update `tabDevice Asset` set warranty_status='Expired' where warranty_expiry < %s", today)
	frappe.db.sql("update `tabDevice Asset` set warranty_status='Expiring Soon' where warranty_expiry >= %s and warranty_expiry <= %s", (today, soon))
	frappe.db.sql("update `tabDevice Asset` set warranty_status='Active' where warranty_expiry > %s", soon)
	frappe.db.commit()


def _managers():
	users = frappe.get_all("Has Role", filters={"role": "IT Manager", "parenttype": "User"}, pluck="parent")
	return [u for u in users if u not in ("Administrator", "Guest") and frappe.db.get_value("User", u, "enabled")]


def warranty_digest():
	"""Weekly (Monday): devices whose warranty ends within the configured number of days."""
	days = frappe.db.get_single_value("Help Desk Settings", "warranty_alert_days") or 60
	rows = frappe.get_all(
		"Device Asset", filters={"warranty_expiry": ["between", [nowdate(), add_days(nowdate(), days)]], "status": ["not in", ["Retired", "Lost"]]},
		fields=["name", "asset_tag", "asset_name", "warranty_expiry"], order_by="warranty_expiry asc", limit_page_length=200,
	)
	to = _managers()
	if not rows or not to:
		return
	body = "".join("<li>{0} — {1} ({2})</li>".format(r.asset_tag, frappe.utils.escape_html(r.asset_name), r.warranty_expiry) for r in rows)
	frappe.sendmail(recipients=to, subject=_("Device warranties ending within {0} days").format(days), message="<ul>{0}</ul>".format(body), delayed=True)


def overdue_tickets_digest():
	"""Daily (08:00): tickets past their due time."""
	rows = frappe.get_all(
		"Support Ticket", filters={"status": ["in", ["Open", "In Progress", "Waiting for User"]], "due_by": ["<", frappe.utils.now_datetime()]},
		fields=["name", "subject", "assigned_to", "due_by", "priority"], order_by="due_by asc", limit_page_length=100,
	)
	to = _managers()
	if not rows or not to:
		return
	body = "".join("<li>{0} — {1} ({2}, {3})</li>".format(r.name, frappe.utils.escape_html(r.subject), r.priority, r.assigned_to or _("Unassigned")) for r in rows)
	frappe.sendmail(recipients=to, subject=_("{0} overdue help desk tickets").format(len(rows)), message="<ul>{0}</ul>".format(body), delayed=True)
