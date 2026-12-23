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


def refresh_contract_status():
	"""Daily: Active -> Expiring Soon -> Expired follows the calendar (Draft, Terminated and Renewed stay as set)."""
	today = nowdate()
	frappe.db.sql("update `tabService Contract` set status='Expired' where status in ('Active','Expiring Soon') and end_date < %s", today)
	frappe.db.sql(
		"""update `tabService Contract` set status='Expiring Soon' where status in ('Active','Expiring Soon') and end_date >= %s
		and end_date <= date_add(%s, interval ifnull(renewal_notice_days, 60) day)""", (today, today))
	frappe.db.sql(
		"""update `tabService Contract` set status='Active' where status in ('Active','Expiring Soon')
		and end_date > date_add(%s, interval ifnull(renewal_notice_days, 60) day)""", today)
	frappe.db.commit()


def contract_digest():
	"""Weekly (Monday): contracts that are ending soon or have just expired."""
	if not _on("digest_contracts"):
		return
	rows = frappe.get_all(
		"Service Contract", filters={"status": ["in", ["Expiring Soon", "Expired"]], "end_date": [">=", add_days(nowdate(), -30)]},
		fields=["name", "contract_title", "vendor", "end_date", "status"], order_by="end_date asc", limit_page_length=200,
	)
	to = _managers()
	if not rows or not to:
		return
	body = "".join("<li>{0} — {1} ({2}, {3}) — {4}</li>".format(r.name, frappe.utils.escape_html(r.contract_title), r.vendor, r.end_date, _(r.status)) for r in rows)
	frappe.sendmail(recipients=to, subject=_("Contracts ending soon or expired"), message="<ul>{0}</ul>".format(body), delayed=True)


def _managers():
	"""Who gets the scheduled lists (Help Desk Settings > Send the lists to)."""
	from aqarat_it.notify import users_with_roles

	roles = {"IT Manager"}
	if frappe.db.get_single_value("Help Desk Settings", "digest_recipients") == "Administrators and limited administrators":
		roles |= {"IT Supervisor", "IT Tickets Admin", "IT Assets Admin", "IT Contracts Admin"}
	return users_with_roles(roles)


def _on(field):
	return bool(frappe.db.get_single_value("Help Desk Settings", field))


def warranty_digest():
	"""Weekly (Monday): devices whose warranty ends within the configured number of days."""
	if not _on("digest_warranty"):
		return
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
	if not _on("digest_overdue_tickets"):
		return
	rows = frappe.get_all(
		"Support Ticket", filters={"status": ["in", ["Open", "In Progress", "Waiting for User"]], "due_by": ["<", frappe.utils.now_datetime()]},
		fields=["name", "subject", "assigned_to", "due_by", "priority"], order_by="due_by asc", limit_page_length=100,
	)
	to = _managers()
	if not rows or not to:
		return
	body = "".join("<li>{0} — {1} ({2}, {3})</li>".format(r.name, frappe.utils.escape_html(r.subject), r.priority, r.assigned_to or _("Unassigned")) for r in rows)
	frappe.sendmail(recipients=to, subject=_("{0} overdue help desk tickets").format(len(rows)), message="<ul>{0}</ul>".format(body), delayed=True)
