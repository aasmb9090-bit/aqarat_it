"""aqarat_it.app_api.exchange - import and export of the data of every document type of the app (data migration).

Importing is ERPNext's own Data Import (so child tables, links, dates, naming and validation behave exactly as in Desk);
this module adds what the web app needs around it:

- a catalogue of the document types, in a sensible loading order (what others link to comes first);
- templates: the exact file layout the importer reads (made by ERPNext's exporter), with or without data, plus a field guide;
- upload of one file, or of a ZIP "migration pack" with one file per document type, loaded one after the other in a background job;
- a preview (headers, first rows, row count), progress, and the rows that failed with the reason;
- export of the records in the same layout (so an export can be edited and imported back to update records);
- the base data (device and ticket categories) of `aqarat_it.base_data`.

Only managers import; export needs the DocType's export permission. """

import csv
import io
import json
import os
import re
import zipfile

import frappe
from frappe import _
from frappe.utils import cint, now_datetime

from aqarat_it import base_data
from aqarat_it.access import require_app
from aqarat_it.api.security import require_manage
from aqarat_it.registry import KINDS

MODULE = "Aqarat IT"
DI = "Data Import"
EXCLUDED = frozenset({"Report Part", "Contract Asset"})
FILE_EXT = (".csv", ".xlsx", ".xls")
MAX_BYTES = 50 * 1024 * 1024
MAX_PACK_FILES = 150
LAYOUT = {
	"Section Break", "Column Break", "Tab Break", "HTML", "Button", "Image", "Heading", "Fold", "Table", "Table MultiSelect",
	"Attach", "Attach Image", "Signature", "Geolocation", "Barcode", "Read Only",
}
KIND_OF = {spec["doctype"]: (key, spec) for key, spec in KINDS.items()}
PACK_KEY = "aqarat_it_exchange_pack::"
DATA_IMPORT = "frappe.core.doctype.data_import.data_import."


# ───────────────────────── catalogue ─────────────────────────
def _doctypes():
	rows = frappe.get_all(
		"DocType", filters={"module": MODULE, "istable": 0, "issingle": 0}, fields=["name", "is_submittable", "allow_import"], order_by="name asc"
	)
	return [r for r in rows if r.name not in EXCLUDED]


def _link_order(names):
	"""Document types sorted so the ones others link to come first (a safe order for loading a migration)."""
	wanted = set(names)
	deps = {}
	for dt in names:
		meta = frappe.get_meta(dt)
		deps[dt] = sorted({df.options for df in meta.get_link_fields() if df.options in wanted and df.options != dt}
			| {c.options for t in meta.get_table_fields() for c in frappe.get_meta(t.options).get_link_fields() if c.options in wanted and c.options != dt})
	done, order, visiting = set(), [], set()

	def visit(dt):
		if dt in done or dt in visiting:
			return
		visiting.add(dt)
		for d in deps.get(dt, []):
			visit(d)
		visiting.discard(dt)
		done.add(dt)
		order.append(dt)

	for dt in names:
		visit(dt)
	return order


def _tables(meta):
	return [{"fieldname": df.fieldname, "label": _(df.label or df.fieldname), "doctype": df.options} for df in meta.get_table_fields()]


@frappe.whitelist()
def catalog():
	"""Every document type that can be imported or exported, in loading order."""
	require_app()
	rows = {r.name: r for r in _doctypes()}
	out = []
	for position, dt in enumerate(_link_order(sorted(rows)), 1):
		meta = frappe.get_meta(dt)
		kind = KIND_OF.get(dt)
		required = [df for df in meta.fields if df.reqd and df.fieldtype not in LAYOUT]
		out.append({
			"doctype": dt,
			"label": _(dt),
			"order": position,
			"kind": kind[0] if kind else None,
			"group": kind[1].get("group") if kind else "other",
			"submittable": bool(rows[dt].is_submittable),
			"tables": _tables(meta),
			"required": len(required),
			"records": frappe.db.count(dt),
			"can_import": bool(rows[dt].allow_import) and bool(frappe.has_permission(dt, "import")),
			"can_export": bool(frappe.has_permission(dt, "export")),
		})
	return out


def _check(doctype, action):
	"""The document type is one of the app's, and the user may import / export it."""
	allowed = {r.name: r for r in _doctypes()}
	if doctype not in allowed:
		frappe.throw(_("{0} cannot be imported or exported here.").format(doctype), frappe.ValidationError)
	if action == "import":
		require_manage()
		if not allowed[doctype].allow_import:
			frappe.throw(_("Importing {0} is not enabled.").format(_(doctype)), frappe.PermissionError)
	if not frappe.has_permission(doctype, action):
		frappe.throw(_("You do not have permission to {0} {1}.").format(_(action), _(doctype)), frappe.PermissionError)


# ───────────────────────── templates and field guide ─────────────────────────
def _field_names(meta, mandatory_only):
	out = []
	for df in meta.fields:
		if df.fieldtype in LAYOUT or df.hidden:
			continue
		if cint(df.read_only) and not df.reqd:
			continue
		if mandatory_only and not df.reqd:
			continue
		out.append(df.fieldname)
	return out


def _export_fields(doctype, mandatory_only=False, with_id=False):
	"""{doctype: [fieldnames]} for the parent and every child table, as ERPNext's exporter expects."""
	meta = frappe.get_meta(doctype)
	fields = {doctype: (["name"] if with_id else []) + _field_names(meta, mandatory_only)}
	for table in meta.get_table_fields():
		child = frappe.get_meta(table.options)
		names = _field_names(child, mandatory_only)
		if names:
			fields[table.options] = (["name"] if with_id else []) + names
	return fields


@frappe.whitelist()
def template(doctype, scope="blank", file_type="Excel", mode="insert", mandatory_only=0, filters=None):
	"""Download the import layout of a document type (the browser opens this URL).

	scope: blank (headers only), five (first five records, as examples) or all (every record, also the way to export for editing).
	mode: insert, or update (adds the ID column, which update imports match on).
	"""
	require_app()
	_check(doctype, "export" if scope in ("all", "five") else "read")
	if file_type not in ("Excel", "CSV"):
		file_type = "Excel"
	update = mode == "update" or scope == "all"
	fields = _export_fields(doctype, bool(cint(mandatory_only)), with_id=update)
	records = {"blank": "blank_template", "five": "5_records", "all": "all"}.get(scope, "blank_template")
	frappe.get_attr(DATA_IMPORT + "download_template")(
		doctype=doctype,
		export_fields=json.dumps(fields),
		export_records=records,
		export_filters=json.dumps(frappe.parse_json(filters) or {}) if filters else None,
		file_type=file_type,
	)


@frappe.whitelist()
def export_data(doctype, file_type="Excel", filters=None):
	"""Download every record (or those matching `filters`) in the import layout; edit it and import it back with "update"."""
	require_app()
	_check(doctype, "export")
	if file_type not in ("Excel", "CSV"):
		file_type = "Excel"
	frappe.get_attr(DATA_IMPORT + "download_template")(
		doctype=doctype,
		export_fields=json.dumps(_export_fields(doctype, False, with_id=True)),
		export_records="by_filter" if filters else "all",
		export_filters=json.dumps(frappe.parse_json(filters)) if filters else None,
		file_type=file_type,
	)


def _guide_rows(doctype):
	rows = []
	for table, meta in [("", frappe.get_meta(doctype))] + [(t.options, frappe.get_meta(t.options)) for t in frappe.get_meta(doctype).get_table_fields()]:
		for df in meta.fields:
			if df.fieldtype in LAYOUT:
				continue
			options = (df.options or "").replace("\n", " | ") if df.fieldtype in ("Select", "Link", "Dynamic Link") else ""
			rows.append({
				"table": _(table) if table else "",
				"fieldname": df.fieldname,
				"label": _(df.label or df.fieldname),
				"fieldtype": df.fieldtype,
				"required": 1 if df.reqd else 0,
				"read_only": 1 if cint(df.read_only) else 0,
				"options": options.strip(" |"),
				"description": df.description or "",
			})
	return rows


@frappe.whitelist()
def guide(doctype):
	"""The fields of a document type for the on-screen guide: name, type, required, allowed values."""
	require_app()
	_check(doctype, "read")
	return {"doctype": doctype, "label": _(doctype), "fields": _guide_rows(doctype)}


def _guide_workbook(doctypes):
	from openpyxl import Workbook
	from openpyxl.styles import Font, PatternFill

	wb = Workbook()
	wb.remove(wb.active)
	headers = ["Table", "Field name", "Label", "Type", "Required", "Read only", "Allowed values / links to", "Notes"]
	for dt in doctypes:
		ws = wb.create_sheet(re.sub(r"[\\/*?:\[\]]", "-", _(dt))[:31] or "Sheet")
		ws.sheet_view.rightToLeft = True
		ws.append([_(h) for h in headers])
		for cell in ws[1]:
			cell.font = Font(bold=True, color="FFFFFF")
			cell.fill = PatternFill("solid", fgColor="1F4E3D")
		for r in _guide_rows(dt):
			ws.append([r["table"], r["fieldname"], r["label"], r["fieldtype"], _("Yes") if r["required"] else "", _("Yes") if r["read_only"] else "", r["options"], r["description"]])
		for col, width in zip("ABCDEFGH", (22, 28, 28, 16, 10, 10, 60, 40)):
			ws.column_dimensions[col].width = width
		ws.freeze_panes = "A2"
	buf = io.BytesIO()
	wb.save(buf)
	return buf.getvalue()


@frappe.whitelist()
def guide_file(doctype=None):
	"""Download the field guide as Excel: one sheet for the document type, or one per document type when none is given."""
	require_app()
	if doctype:
		_check(doctype, "read")
		names, filename = [doctype], "%s - field guide.xlsx" % doctype
	else:
		names, filename = [r.name for r in _doctypes() if frappe.has_permission(r.name, "read")], "aqarat-it - field guide.xlsx"
	frappe.response["filename"] = filename
	frappe.response["filecontent"] = _guide_workbook(names)
	frappe.response["type"] = "binary"


@frappe.whitelist()
def templates_zip(only_importable=1, file_type="Excel"):
	"""Download one blank template per document type, numbered in loading order (01_Court Type.xlsx ...): the shape of a migration pack."""
	require_manage()
	ext = ".csv" if file_type == "CSV" else ".xlsx"
	rows = [r for r in catalog() if r["can_import"] or not cint(only_importable)]
	buf = io.BytesIO()
	with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
		for r in rows:
			try:
				frappe.response.pop("filecontent", None)
				frappe.get_attr(DATA_IMPORT + "download_template")(
					doctype=r["doctype"], export_fields=json.dumps(_export_fields(r["doctype"])), export_records="blank_template", file_type="CSV" if ext == ".csv" else "Excel",
				)
				content = frappe.response.get("filecontent")
				if content:
					zf.writestr("%02d_%s%s" % (r["order"], r["doctype"], ext), content)
			except Exception:  # noqa: BLE001 - one broken layout must not stop the others
				frappe.log_error(title="Aqarat exchange template: %s" % r["doctype"])
		zf.writestr("README.txt", _README)
	frappe.response.pop("filecontent", None)
	frappe.response["filename"] = "aqarat-it-import-templates.zip"
	frappe.response["filecontent"] = buf.getvalue()
	frappe.response["type"] = "binary"


_README = """Aqarat IT Help Desk - import templates
========================
One file per document type, numbered in the order they should be loaded (what other types link to comes first).
Fill in the rows, keep the header row as it is, and upload the files (or this ZIP with only the files you filled) in
Data exchange > Import. Files are loaded in the order of their names. Rows of child tables (for example the parties of
a case) follow the main row and leave the main columns empty.
"""


# ───────────────────────── upload ─────────────────────────
def _form(key, default=None):
	value = frappe.form_dict.get(key) if frappe.form_dict else None
	return value if value not in (None, "", "undefined", "null") else default


def _uploaded():
	files = frappe.request.files if frappe.request else None
	f = files.get("file") if files else None
	if not f or not f.filename:
		frappe.throw(_("Choose a file to upload."))
	content = f.stream.read()
	if not content:
		frappe.throw(_("The file is empty."))
	if len(content) > MAX_BYTES:
		frappe.throw(_("The file is larger than {0} MB.").format(MAX_BYTES // (1024 * 1024)))
	return os.path.basename(f.filename).strip() or "file", content


def _doctype_of(filename, known):
	"""'03_Court Master.xlsx' / 'court_master.csv' / 'المحاكم.csv' -> 'Court Master' (None when the name matches no document type)."""
	stem = os.path.splitext(os.path.basename(filename))[0]
	stem = re.sub(r"^\s*\d+\s*[-_. ]\s*", "", stem)
	stem = re.sub(r"\s*\(\d+\)\s*$", "", stem).strip()  # "Court Master (1).xlsx" from a repeated download
	key = re.sub(r"[\s_\-]+", " ", stem).casefold()
	for dt in known:
		if key in (re.sub(r"[\s_\-]+", " ", dt).casefold(), re.sub(r"[\s_\-]+", " ", _(dt)).casefold()):
			return dt
	return None


def _make_import(doctype, filename, content, mode="insert", submit=0):
	"""A Data Import that reads this file (created, not started)."""
	file = frappe.get_doc({"doctype": "File", "file_name": filename, "content": content, "is_private": 1})
	file.flags.ignore_permissions = True
	file.save()
	doc = frappe.new_doc(DI)
	doc.reference_doctype = doctype
	doc.import_type = "Update Existing Records" if mode == "update" else "Insert New Records"
	doc.import_file = file.file_url
	doc.mute_emails = 1
	doc.submit_after_import = 1 if cint(submit) and frappe.get_meta(doctype).is_submittable else 0
	doc.flags.ignore_permissions = True
	doc.insert()
	return doc


@frappe.whitelist(methods=["POST"])
def upload():
	"""Multipart: file (+ doctype, mode insert|update, submit). One CSV / Excel file makes one import; a ZIP makes a migration pack."""
	require_app()
	require_manage()
	name, content = _uploaded()
	ext = os.path.splitext(name)[1].lower()
	mode = "update" if _form("mode") == "update" else "insert"
	if ext == ".zip":
		return _make_pack(content, mode, cint(_form("submit", 0)))
	if ext not in FILE_EXT:
		frappe.throw(_("Upload a CSV or Excel file, or a ZIP of them."))
	doctype = _form("doctype") or _doctype_of(name, [r.name for r in _doctypes()])
	if not doctype:
		frappe.throw(_("Choose the document type this file belongs to."))
	_check(doctype, "import")
	doc = _make_import(doctype, name, content, mode, cint(_form("submit", 0)))
	return {"kind": "single", "import": doc.name, "doctype": doctype, "file": name}


def _make_pack(content, mode, submit):
	try:
		zf = zipfile.ZipFile(io.BytesIO(content))
	except zipfile.BadZipFile:
		frappe.throw(_("The ZIP file is damaged."))
	known = [r.name for r in _doctypes()]
	members = sorted(
		m for m in zf.namelist()
		if not m.endswith("/") and "__MACOSX" not in m and not os.path.basename(m).startswith((".", "~")) and os.path.splitext(m)[1].lower() in FILE_EXT
	)
	if not members:
		frappe.throw(_("The ZIP has no CSV or Excel files."))
	if len(members) > MAX_PACK_FILES:
		frappe.throw(_("A migration pack can have at most {0} files.").format(MAX_PACK_FILES))
	items, skipped = [], []
	for m in members:
		doctype = _doctype_of(m, known)
		if not doctype:
			skipped.append({"file": m, "reason": _("The file name does not match a document type")})
			continue
		try:
			_check(doctype, "import")
			data = zf.read(m)
			if not data:
				skipped.append({"file": m, "reason": _("The file is empty")})
				continue
			doc = _make_import(doctype, os.path.basename(m), data, mode, submit)
			items.append({"file": m, "doctype": doctype, "import": doc.name, "state": "waiting"})
		except Exception as e:  # noqa: BLE001 - report it and carry on with the other files
			frappe.db.rollback()
			skipped.append({"file": m, "reason": str(e)[:200]})
	if not items:
		return {"kind": "pack", "pack": None, "items": [], "skipped": skipped}
	pack = frappe.generate_hash(length=10)
	state = {"id": pack, "state": "waiting", "items": items, "skipped": skipped, "user": frappe.session.user, "at": str(now_datetime())}
	_set_pack(pack, state)
	return {"kind": "pack", "pack": pack, "items": items, "skipped": skipped}


# ───────────────────────── preview ─────────────────────────
def _own_import(name):
	doc = frappe.get_doc(DI, name)
	if doc.owner != frappe.session.user:
		require_manage()
	return doc


def _read_rows(doc):
	"""Every row of the uploaded file as a list of cell lists."""
	file_name = frappe.db.get_value("File", {"file_url": doc.import_file}, "name")
	content = frappe.get_doc("File", file_name).get_content()
	if doc.import_file.lower().endswith((".xlsx", ".xls")):
		from frappe.utils.xlsxutils import read_xlsx_file_from_attached_file

		return read_xlsx_file_from_attached_file(fcontent=content)
	from frappe.utils.csvutils import read_csv_content

	return read_csv_content(content.decode("utf-8-sig") if isinstance(content, bytes) else content)


@frappe.whitelist()
def preview(import_name, rows=8):
	"""Headers, the first rows, the number of data rows and the importer's own warnings about the layout."""
	require_app()
	require_manage()
	doc = _own_import(import_name)
	data = _read_rows(doc)
	cells = lambda row: ["" if c is None else str(c) for c in row]  # noqa: E731
	header = cells(data[0]) if data else []
	body = [cells(r) for r in data[1:] if any(c not in (None, "") for c in r)]
	warnings = []
	try:
		result = frappe.get_attr(DATA_IMPORT + "get_preview_from_template")(doc.name)
		for w in (result.get("warnings") if hasattr(result, "get") else None) or []:
			warnings.append({"row": w.get("row"), "field": w.get("field"), "message": w.get("message")})
	except Exception as e:  # noqa: BLE001 - the importer reports the same problems row by row when it runs
		warnings.append({"row": None, "field": None, "message": str(e)[:300]})
	return {
		"import": doc.name, "doctype": doc.reference_doctype, "mode": doc.import_type, "header": header,
		"rows": body[: cint(rows) or 8], "row_count": len(body), "warnings": warnings[:40],
	}


# ───────────────────────── run + progress ─────────────────────────
@frappe.whitelist(methods=["POST"])
def start(import_name):
	"""Start a single import (a background job; the screen polls `status`)."""
	require_app()
	require_manage()
	doc = _own_import(import_name)
	_check(doc.reference_doctype, "import")
	doc.start_import()
	return status(import_name)


def _log_counts(name):
	if not frappe.db.exists("DocType", "Data Import Log"):
		return None
	ok = frappe.db.count("Data Import Log", {"data_import": name, "success": 1})
	failed = frappe.db.count("Data Import Log", {"data_import": name, "success": 0})
	return ok, failed


@frappe.whitelist()
def status(import_name):
	"""Progress and the failures of one import."""
	require_app()
	doc = _own_import(import_name)
	counts = _log_counts(doc.name)
	out = {
		"import": doc.name, "doctype": doc.reference_doctype, "status": doc.status, "total": cint(doc.payload_count),
		"done": counts[0] if counts else None, "failed": counts[1] if counts else None, "desk_url": "/app/data-import/%s" % doc.name, "errors": [],
	}
	if counts and counts[1]:
		for log in frappe.get_all("Data Import Log", filters={"data_import": doc.name, "success": 0}, fields=["row_indexes", "messages", "exception"], order_by="log_index asc", limit_page_length=30):
			rows = frappe.parse_json(log.row_indexes) if log.row_indexes else []
			messages = []
			for m in frappe.parse_json(log.messages) if log.messages else []:
				messages.append(frappe.utils.strip_html(m.get("message") or "") if isinstance(m, dict) else str(m))
			out["errors"].append({"rows": rows, "message": " ".join(messages) or (log.exception or "")[-300:]})
	return out


@frappe.whitelist()
def errors_file(import_name):
	"""Download the rows that failed, in the import layout, ready to fix and upload again."""
	require_app()
	require_manage()
	_own_import(import_name)
	frappe.get_attr(DATA_IMPORT + "download_errored_template")(import_name)


@frappe.whitelist()
def log_file(import_name):
	"""Download the full import log (every row with its result)."""
	require_app()
	require_manage()
	_own_import(import_name)
	frappe.get_attr(DATA_IMPORT + "download_import_log")(import_name)


# ───────────────────────── migration packs ─────────────────────────
def _set_pack(pack, state):
	frappe.cache().set_value(PACK_KEY + pack, state, expires_in_sec=7 * 24 * 3600)


def _get_pack(pack):
	return frappe.cache().get_value(PACK_KEY + pack)


@frappe.whitelist(methods=["POST"])
def start_pack(pack):
	"""Run the pack in the background: its files are imported one after the other, in the order of their names."""
	require_app()
	require_manage()
	state = _get_pack(pack)
	if not state:
		frappe.throw(_("This migration pack has expired. Upload it again."))
	if state["state"] == "running":
		return pack_status(pack)
	state["state"] = "running"
	_set_pack(pack, state)
	frappe.enqueue("aqarat_it.app_api.exchange.run_pack", pack=pack, queue="long", timeout=4 * 3600, enqueue_after_commit=True)
	return pack_status(pack)


def run_pack(pack):
	"""Background job: import each file with ERPNext's importer and note how it ended."""
	state = _get_pack(pack)
	if not state:
		return
	runner = frappe.get_attr(DATA_IMPORT + "start_import")
	for item in state["items"]:
		item["state"] = "running"
		_set_pack(pack, state)
		try:
			runner(item["import"])
			final = frappe.db.get_value(DI, item["import"], "status")
			item["state"] = {"Success": "done", "Partial Success": "partial"}.get(final, "failed")
		except Exception:  # noqa: BLE001
			frappe.log_error(title="Aqarat migration pack: %s" % item["file"])
			item["state"] = "failed"
		frappe.db.commit()
		_set_pack(pack, state)
	state["state"] = "done"
	_set_pack(pack, state)


@frappe.whitelist()
def pack_status(pack):
	require_app()
	require_manage()
	state = _get_pack(pack)
	if not state:
		return {"pack": pack, "state": "expired", "items": [], "skipped": []}
	items = []
	for item in state["items"]:
		counts = _log_counts(item["import"])
		items.append({**item, "total": cint(frappe.db.get_value(DI, item["import"], "payload_count")), "done": counts[0] if counts else None, "failed": counts[1] if counts else None})
	return {"pack": pack, "state": state["state"], "items": items, "skipped": state.get("skipped", [])}


# ───────────────────────── base data ─────────────────────────
@frappe.whitelist()
def base_data_status():
	require_app()
	require_manage()
	return [{"doctype": dt, "label": _(dt), "total": total, "present": present} for dt, (total, present) in base_data.counts().items()]


@frappe.whitelist(methods=["POST"])
def load_base_data():
	"""Create the reference data that is missing (existing records are never changed)."""
	require_app()
	require_manage()
	made = base_data.load()
	return {"created": made, "status": base_data_status()}
