import frappe
from frappe import _
from frappe.utils import add_days, cint, date_diff, flt, nowdate, now_datetime


def execute(filters=None):
	filters = frappe._dict(filters or {})
	return get_columns(filters), get_data(filters)

GROUPS = {"Category": "category", "Status": "status", "Priority": "priority", "Assigned to": "assigned_to"}


def get_columns(filters):
	return [
		{"label": _(filters.get("group_by") or "Category"), "fieldname": "grp", "fieldtype": "Data", "width": 200},
		{"label": _("Tickets"), "fieldname": "total", "fieldtype": "Int", "width": 90},
		{"label": _("Open"), "fieldname": "open_count", "fieldtype": "Int", "width": 90},
		{"label": _("Resolved"), "fieldname": "resolved_count", "fieldtype": "Int", "width": 100},
		{"label": _("Overdue"), "fieldname": "overdue_count", "fieldtype": "Int", "width": 90},
		{"label": _("Avg. resolution (hours)"), "fieldname": "avg_hours", "fieldtype": "Float", "width": 160},
	]


def get_data(filters):
	field = GROUPS.get(filters.get("group_by") or "Category", "category")
	conditions, values = ["1=1"], {"now": now_datetime()}
	if filters.get("from_date"):
		conditions.append("date(opened_on) >= %(from_date)s")
		values["from_date"] = filters["from_date"]
	if filters.get("to_date"):
		conditions.append("date(opened_on) <= %(to_date)s")
		values["to_date"] = filters["to_date"]
	return frappe.db.sql(
		f"""select ifnull(nullif({field}, ''), %(none)s) as grp, count(*) as total,
		sum(status in ('Open', 'In Progress', 'Waiting for User')) as open_count,
		sum(status in ('Resolved', 'Closed')) as resolved_count,
		sum(status in ('Open', 'In Progress', 'Waiting for User') and due_by < %(now)s) as overdue_count,
		avg(case when resolved_on is not null then timestampdiff(minute, opened_on, resolved_on) / 60 end) as avg_hours
		from `tabSupport Ticket` where {" and ".join(conditions)} group by grp order by total desc""",
		{**values, "none": _("Not set")}, as_dict=True)
