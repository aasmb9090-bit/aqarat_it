"""Helpers shared by the whitelisted API modules of the React app."""

import json
import re

import frappe
from frappe import _
from frappe.utils import add_days, cint, flt, get_first_day, nowdate

MAX_PAGE = 100


def parse(value, default=None):
	"""Arguments arrive as JSON strings from the browser."""
	if value in (None, ""):
		return default
	if isinstance(value, (dict, list)):
		return value
	try:
		return json.loads(value)
	except (TypeError, ValueError):
		return value


def paging(start=0, page_length=20):
	return max(cint(start), 0), min(max(cint(page_length), 1), MAX_PAGE)


def count(doctype, filters=None, or_filters=None):
	"""Permission-aware COUNT."""
	rows = frappe.get_list(doctype, filters=filters or [], or_filters=or_filters or None, fields=["count(name) as c"])
	return cint(rows[0].c) if rows else 0


def page_response(total, rows, start, page_length):
	return {
		"total": total,
		"rows": rows,
		"start": start,
		"page_length": page_length,
		"has_more": start + len(rows) < total,
	}


def like_filters(search, fields):
	"""or_filters for a free-text search."""
	search = (search or "").strip()
	if not search or not fields:
		return None
	return [[f, "like", f"%{search}%"] for f in fields]


def get_doc_checked(doctype, name, ptype="read"):
	"""Load a document and enforce record-level permission (User Permissions included)."""
	if not frappe.db.exists(doctype, name):
		frappe.throw(_("{0} {1} not found").format(_(doctype), name), frappe.DoesNotExistError)
	doc = frappe.get_doc(doctype, name)
	doc.check_permission(ptype)
	return doc


def desk_url(doctype, name):
	"""Link to the standard Desk form (every record page offers it as the escape hatch)."""
	return "/app/{0}/{1}".format(doctype.lower().replace(" ", "-"), name)


def default_company():
	return frappe.defaults.get_user_default("Company") or frappe.defaults.get_global_default("company")


_DATE_TOKEN = re.compile(r"^\{(today|month_start|year_start)([+-]\d+)?\}$")


def date_token(value):
	"""{today}, {today+N}, {today-N}, {month_start}, {year_start} -> ISO date strings; other values pass through."""
	if not isinstance(value, str):
		return value
	m = _DATE_TOKEN.match(value)
	if not m:
		return value
	base, delta = m.group(1), cint(m.group(2) or 0)
	today = nowdate()
	if base == "month_start":
		return str(get_first_day(today))
	if base == "year_start":
		return today[:4] + "-01-01"
	return str(add_days(today, delta)) if delta else today


def context_token(value):
	"""date tokens plus {company} and {user}."""
	value = date_token(value)
	if value == "{company}":
		return default_company() or ""
	if value == "{user}":
		return frappe.session.user
	return value


def money(value):
	return flt(value)
