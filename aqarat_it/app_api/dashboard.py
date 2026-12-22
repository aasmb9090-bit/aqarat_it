"""aqarat_it.app_api.dashboard - the home screen: tiles, charts and latest documents (registry.DASHBOARD)."""

import frappe
from frappe.utils import add_days, cint, flt, getdate, nowdate

from aqarat_it.access import is_staff, require_app
from aqarat_it.app_api.common import count
from aqarat_it.app_api.documents import base_filters, clean_filters, get_kind, get_scope, list_fields, row_of
from aqarat_it.registry import DASHBOARD, USER_DASHBOARD


def _tile(tile):
	if tile.get("kind"):
		spec = get_kind(tile["kind"])
		doctype = spec["doctype"]
		meta = frappe.get_meta(doctype)
		filters = base_filters(spec, meta) + clean_filters(meta, get_scope(spec, tile["scope"])["filters"])
		to = "/{0}?scope={1}".format(tile["kind"], tile["scope"])
	else:
		doctype, to = tile["doctype"], tile.get("to")
		filters = clean_filters(frappe.get_meta(doctype), tile.get("filters", []))
	try:
		if tile.get("agg") == "sum":
			rows = frappe.get_list(doctype, filters=filters, fields=[f"sum({tile['field']}) as v"])
			value = flt(rows[0].v) if rows else 0
		else:
			value = count(doctype, filters)
	except Exception:  # noqa: BLE001 - e.g. no permission on this doctype: show a dash, keep the page
		value = None
	return {
		"key": tile["key"],
		"label": tile["label"],
		"value": value,
		"money": tile.get("agg") == "sum" and tile.get("money", True),
		"tone": tile.get("tone", "default"),
		"icon": tile.get("icon"),
		"to": to,
	}


def _safe(fn):
	try:
		return fn()
	except Exception:  # noqa: BLE001 - one chart without permission must not break the page
		return None


def _status_chart(key, title, doctype, field, filters=None):
	if not frappe.has_permission(doctype, "read"):
		return None
	rows = frappe.get_list(doctype, filters=filters or [], fields=[field, "count(name) as c"], group_by=field)
	data = [{"label": r.get(field) or "—", "value": cint(r.c)} for r in rows]
	return {"key": key, "title": title, "type": "donut", "data": data} if data else None


def _tickets_by_status():
	return _status_chart("ticket_status", "Tickets by status", "Support Ticket", "status")


def _tickets_by_category():
	return _status_chart("ticket_category", "Tickets by category", "Support Ticket", "category")


def _assets_by_status():
	return _status_chart("asset_status", "Devices by status", "Device Asset", "status", [["status", "not in", ["Retired", "Lost"]]])


def _assets_by_category():
	return _status_chart("asset_category", "Devices by category", "Device Asset", "asset_category", [["status", "not in", ["Retired", "Lost"]]])


def _tickets_per_day():
	"""Tickets opened per day over the last 14 days."""
	doctype = "Support Ticket"
	if not frappe.has_permission(doctype, "read"):
		return None
	end = getdate(nowdate())
	start = getdate(add_days(end, -13))
	rows = frappe.get_list(doctype, filters=[["opened_on", ">=", str(start)]], fields=["opened_on"], limit_page_length=5000)
	days = [str(add_days(start, i)) for i in range(14)]
	counts = dict.fromkeys(days, 0)
	for r in rows:
		key = str(getdate(r.opened_on))
		if key in counts:
			counts[key] += 1
	return {
		"key": "tickets-per-day",
		"title": "Tickets opened in the last 14 days",
		"type": "bars",
		"series": [{"label": "Tickets", "values": [counts[d] for d in days]}],
		"categories": [d[5:] for d in days],
		"money": False,
	}


@frappe.whitelist()
def get_dashboard():
	require_app()
	staff = is_staff()
	config = DASHBOARD if staff else USER_DASHBOARD
	recent = []
	for block in config["recent"]:
		spec = get_kind(block["kind"])
		meta = frappe.get_meta(spec["doctype"])
		try:
			rows = frappe.get_list(
				spec["doctype"],
				filters=base_filters(spec, meta) + clean_filters(meta, block.get("filters", [])),
				fields=list_fields(spec, meta),
				order_by=block.get("order", "modified desc"),
				limit_page_length=block.get("limit", 5),
			)
		except Exception:  # noqa: BLE001
			rows = []
		if rows:
			recent.append({"kind": block["kind"], "title": block["title"], "rows": [row_of(spec, r) for r in rows]})
	charts = []
	if staff:
		charts = [c for c in (_safe(_tickets_per_day), _safe(_tickets_by_status), _safe(_assets_by_status), _safe(_tickets_by_category), _safe(_assets_by_category)) if c]
	return {"tiles": [_tile(t) for t in config["tiles"]], "charts": charts, "recent": recent}
