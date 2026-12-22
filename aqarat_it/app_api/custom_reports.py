"""Any Report the user may run (this app's six script reports first), shown with the app's look.

Reports are read from the Report doctype and executed by Frappe's own `frappe.desk.query_report.run`, so
permissions, filters and results are exactly what Desk gives. Script Reports keep their filter definitions in a
.js file the browser cannot read, so `registry.REPORT_FILTERS` describes the ones of this app.
"""

import frappe
from frappe import _
from frappe.desk.query_report import run as run_query_report
from frappe.utils import getdate, nowdate

from aqarat_it.access import require_app
from aqarat_it.app_api.common import date_token, default_company, desk_url, parse
from aqarat_it.registry import REPORT_FILTERS

FEATURED_MODULES = ["Aqarat IT"]
MAX_ROWS = 2000


def _is_permitted(name):
	try:
		return bool(frappe.get_doc("Report", name).is_permitted())
	except Exception:  # noqa: BLE001 - a broken report must not break the list
		return False


def _default_filters():
	today = getdate(nowdate())
	company = default_company()
	out = {"from_date": str(today.replace(month=1, day=1)), "to_date": str(today)}
	if company:
		out["company"] = company
	return out


def _filter_defs(name):
	out = []
	for f in REPORT_FILTERS.get(name, []):
		item = dict(f)
		item["default"] = date_token(f.get("default"))
		out.append(item)
	return out


@frappe.whitelist()
def list_reports(search=None):
	require_app()
	search = (search or "").strip().lower()
	rows = frappe.get_all(
		"Report",
		filters={"disabled": 0},
		fields=["name", "ref_doctype", "report_type", "module", "is_standard"],
		order_by="is_standard desc, name asc",
		limit_page_length=1000,
	)
	out = []
	for r in rows:
		if search and search not in f"{r.name} {r.ref_doctype or ''} {r.module or ''}".lower():
			continue
		if not _is_permitted(r.name):
			continue
		out.append(
			{
				"name": r.name,
				"ref_doctype": r.ref_doctype,
				"report_type": r.report_type,
				"module": r.module,
				"custom": r.is_standard != "Yes",
				"featured": r.module in FEATURED_MODULES,
				"filters": _filter_defs(r.name),
			}
		)
	out.sort(key=lambda r: (not r["featured"], r["name"]))
	return {"reports": out, "defaults": _default_filters()}


def _column(c, index):
	if isinstance(c, str):  # Query Report: "Label:Type/Options:Width"
		parts = c.split(":")
		label = parts[0]
		fieldtype, _sep, options = (parts[1] if len(parts) > 1 else "Data").partition("/")
		return {"fieldname": frappe.scrub(label) or f"c{index}", "label": label, "fieldtype": fieldtype or "Data", "options": options or None}
	return {
		"fieldname": c.get("fieldname") or f"c{index}",
		"label": c.get("label") or c.get("fieldname") or "",
		"fieldtype": c.get("fieldtype") or "Data",
		"options": c.get("options") if isinstance(c.get("options"), str) else None,
	}


@frappe.whitelist()
def run(report, filters=None):
	require_app()
	if not frappe.db.exists("Report", report):
		frappe.throw(_("Unknown report {0}").format(report), frappe.DoesNotExistError)
	doc = frappe.get_doc("Report", report)
	if not doc.is_permitted():
		frappe.throw(_("Not permitted"), frappe.PermissionError)

	clean = {k: v for k, v in (parse(filters, {}) or {}).items() if v not in (None, "")}
	result = run_query_report(report_name=report, filters=clean, ignore_prepared_report=True) or {}
	columns = [_column(c, i) for i, c in enumerate(result.get("columns") or [])]
	seen = set()
	for i, col in enumerate(columns):  # list rows are matched by position, so names must be unique
		if col["fieldname"] in seen:
			col["fieldname"] = f"{col['fieldname']}_{i}"
		seen.add(col["fieldname"])

	rows = []
	for raw in (result.get("result") or [])[:MAX_ROWS]:
		if isinstance(raw, dict):
			rows.append({c["fieldname"]: raw.get(c["fieldname"]) for c in columns})
		elif isinstance(raw, (list, tuple)):
			rows.append({c["fieldname"]: raw[i] if i < len(raw) else None for i, c in enumerate(columns)})

	summary = [{"label": s.get("label"), "value": s.get("value")} for s in (result.get("report_summary") or []) if isinstance(s, dict)]
	return {
		"key": report,
		"name": report,
		"report_type": doc.report_type,
		"columns": columns,
		"rows": rows,
		"truncated": len(result.get("result") or []) > MAX_ROWS,
		"message": result.get("message") if isinstance(result.get("message"), str) else None,
		"summary": summary,
		"desk_url": desk_url("Report", report).replace("/app/report/", "/app/query-report/"),
	}
