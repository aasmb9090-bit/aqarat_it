"""aqarat_it.app_api.documents - generic list / detail / form / actions over the app's DocTypes.

Which documents, columns, forms and buttons exist is described by `registry.KINDS`. Everything runs through
permission-aware Frappe calls (get_list, get_doc + check_permission, doc.save): nothing is stored by this
layer and the business rules stay in the DocType controllers and in the DocType hooks.
"""

import re

import frappe
from frappe import _
from frappe.utils import cint, flt

from aqarat_it.access import is_staff, require_app
from aqarat_it.workflow import workflow_actions
from aqarat_it.app_api.common import (
	context_token,
	count,
	date_token,
	desk_url,
	get_doc_checked,
	like_filters,
	page_response,
	paging,
	parse,
)
from aqarat_it.registry import GROUPS, KINDS

STANDARD = {"name", "docstatus", "creation", "modified", "owner"}
DOCSTATUS = {0: "Draft", 1: "Submitted", 2: "Cancelled"}
SKIP_FIELDTYPES = {"Section Break", "Column Break", "Tab Break", "HTML", "Button", "Heading", "Fold", "Image"}
TEMPLATE = re.compile(r"\{(\w+)\}")


# ───────────────────────── registry access ─────────────────────────
def get_kind(kind):
	spec = KINDS.get(kind)
	if not spec:
		frappe.throw(_("Unknown document type {0}").format(kind), frappe.DoesNotExistError)
	return spec


def kind_for_doctype(doctype):
	for key, spec in KINDS.items():
		if spec["doctype"] == doctype:
			return key
	return None


def has_field(meta, fieldname):
	return fieldname in STANDARD or meta.get_field(fieldname) is not None


def clean_filters(meta, filters):
	"""Registry filters with tokens resolved; filters on fields this site lacks are dropped."""
	out = []
	for fieldname, op, value in filters:
		if not has_field(meta, fieldname):
			continue
		out.append([fieldname, op, [context_token(v) for v in value] if isinstance(value, list) else context_token(value)])
	return out


def base_filters(spec, meta):
	return clean_filters(meta, spec.get("base_filters", []))


def get_scope(spec, key):
	for scope in spec["scopes"]:
		if scope["key"] == key:
			return scope
	return spec["scopes"][0]


def list_fields(spec, meta):
	wanted = ["name", "docstatus"]
	for key in ("party", "party_ar", "date", "amount", "currency", "status", "extra_amount", "image"):
		if spec.get(key):
			wanted.append(spec[key])
	if spec.get("status_map"):
		wanted.append(spec["status_map"]["field"])
	wanted += spec.get("meta", [])
	seen, out = set(), []
	for f in wanted:
		if f not in seen and has_field(meta, f):
			seen.add(f)
			out.append(f)
	return out


def status_of(spec, row):
	if spec.get("status") and row.get(spec["status"]) not in (None, ""):
		value = row.get(spec["status"])
		if isinstance(value, (int, float)) and spec.get("status_map"):
			return spec["status_map"]["values"].get(cint(value), "")
		return value
	mapping = spec.get("status_map")
	if mapping:
		return mapping["values"].get(cint(row.get(mapping["field"])), "")
	if not frappe.get_meta(spec["doctype"]).is_submittable:
		return ""  # only submittable documents have a Draft / Submitted / Cancelled state
	return DOCSTATUS.get(cint(row.get("docstatus")), "")


def title_of(spec, row):
	"""The title of a row; kinds with a Arabic title field (party_ar) show it when the user's language is Arabic."""
	if spec.get("party_ar") and (frappe.local.lang or "en").startswith("ar") and row.get(spec["party_ar"]):
		return row.get(spec["party_ar"])
	return (row.get(spec["party"]) if spec.get("party") else None) or row.get("name")


def row_of(spec, r):
	return {
		"name": r.get("name"),
		"title": title_of(spec, r),
		"status": status_of(spec, r),
		"docstatus": cint(r.get("docstatus")),
		"date": r.get(spec["date"]) if spec.get("date") else None,
		"amount": flt(r.get(spec["amount"])) if spec.get("amount") and r.get(spec["amount"]) is not None else None,
		"extra_amount": flt(r.get(spec["extra_amount"])) if spec.get("extra_amount") else None,
		"currency": r.get(spec["currency"]) if spec.get("currency") else None,
		"meta": [str(r.get(f)) for f in spec.get("meta", []) if r.get(f)],
		"image": r.get(spec["image"]) if spec.get("image") else None,
	}


def _can_create(spec):
	return bool(spec.get("form")) and not spec.get("no_create") and bool(frappe.has_permission(spec["doctype"], "create"))


def kinds_config():
	"""What the UI needs to build navigation and list screens."""
	out = []
	for kind, spec in KINDS.items():
		if not frappe.has_permission(spec["doctype"], "read") or (spec.get("staff_only") and not is_staff()):
			continue
		out.append(
			{
				"kind": kind,
				"doctype": spec["doctype"],
				"title": spec["title"],
				"singular": spec["singular"],
				"icon": spec.get("icon", "file-text"),
				"group": spec.get("group"),
				"scopes": [{"key": s["key"], "label": s["label"]} for s in spec["scopes"]],
				"has_amount": bool(spec.get("amount")),
				"extra_label": spec.get("extra_label"),
				"search_hint": spec.get("search_hint"),
				"can_create": _can_create(spec),
				"documents": False,
				"new_url": "/app/{0}/new".format(spec["doctype"].lower().replace(" ", "-")),
			}
		)
	return out


def groups_config():
	return [dict(g) for g in GROUPS]


# ───────────────────────── list ─────────────────────────
def child_parents(spec, field, value):
	"""Parents (of this kind) whose child table has a row with field = value, e.g. the handovers that include a device."""
	child, child_field = spec["child_filters"][field]
	return frappe.get_all(child, filters={child_field: value, "parenttype": spec["doctype"]}, pluck="parent", limit_page_length=0) or [""]


@frappe.whitelist()
def list_docs(kind, scope="", search=None, start=0, page_length=20, filters=None):
	require_app()
	spec = get_kind(kind)
	meta = frappe.get_meta(spec["doctype"])
	start, page_length = paging(start, page_length)
	flt_ = base_filters(spec, meta) + clean_filters(meta, get_scope(spec, scope)["filters"])
	for field, value in (parse(filters, {}) or {}).items():  # exact-match filters from "related" screens
		if field in spec.get("child_filters", {}) and value not in (None, ""):
			flt_.append(["name", "in", child_parents(spec, field, value)])
		elif has_field(meta, field) and value not in (None, ""):
			flt_.append([field, "=", value])
	or_filters = like_filters(search, [f for f in spec["search"] if has_field(meta, f)])
	total = count(spec["doctype"], flt_, or_filters)
	rows = frappe.get_list(
		spec["doctype"],
		filters=flt_,
		or_filters=or_filters,
		fields=list_fields(spec, meta),
		order_by=spec.get("order", "modified desc"),
		limit_start=start,
		limit_page_length=page_length,
	)
	return page_response(total, [row_of(spec, r) for r in rows], start, page_length)


@frappe.whitelist()
def scope_counts(kind):
	require_app()
	spec = get_kind(kind)
	meta = frappe.get_meta(spec["doctype"])
	base = base_filters(spec, meta)
	return {s["key"]: count(spec["doctype"], base + clean_filters(meta, s["filters"])) for s in spec["scopes"]}


# ───────────────────────── value templates / conditions ─────────────────────────
def _value_of(doc, key):
	value = doc.get(key)
	return value


def render(value, doc=None, params=None):
	"""Resolve "{token}" templates. A value that is exactly one token keeps its type."""
	if not isinstance(value, str) or "{" not in value:
		return value
	params = params or {}
	whole = TEMPLATE.fullmatch(value)

	def lookup(key):
		if key in params and params[key] not in (None,):
			return params[key]
		if key in ("today", "month_start", "year_start", "company", "user"):
			return context_token("{%s}" % key)
		if doc is not None and doc.get(key) is not None:
			return doc.get(key)
		return None

	if whole:
		key = whole.group(1)
		if key in params or doc is not None or key in ("today", "company", "user", "month_start", "year_start"):
			got = lookup(key)
			return "" if got is None else got
	dated = date_token(value)
	if dated != value:
		return dated
	return TEMPLATE.sub(lambda m: str("" if lookup(m.group(1)) is None else lookup(m.group(1))), value)


def render_all(mapping, doc=None, params=None):
	return {k: render(v, doc, params) for k, v in (mapping or {}).items()}


def when_ok(doc, when):
	for key, allowed in (when or {}).items():
		current = doc.get(key)
		if isinstance(allowed, dict):  # {">": 0}
			for op, ref in allowed.items():
				if op == ">" and not flt(current) > flt(ref):
					return False
				if op == "<" and not flt(current) < flt(ref):
					return False
				if op == "=" and current != ref:
					return False
			continue
		if key == "docstatus":
			if cint(doc.docstatus) != cint(allowed):
				return False
			continue
		allowed = allowed if isinstance(allowed, (list, tuple)) else [allowed]
		empty_ok = None in allowed or "" in allowed
		if current in (None, ""):
			if not empty_ok:
				return False
		elif current not in allowed and not (key in ("is_active", "is_read") and cint(current) in [cint(a) for a in allowed if a is not None]):
			return False
	return True


def action_allowed(doc, action):
	if action.get("staff") and not is_staff():
		return False
	if not when_ok(doc, action.get("when")):
		return False
	for doctype, ptype in action.get("requires", []):
		if not frappe.has_permission(doctype, ptype):
			return False
	if action.get("set") and not doc.has_permission("write"):
		return False
	return True


def public_action(doc, action):
	params = []
	for p in action.get("params", []):
		item = {k: v for k, v in p.items() if k != "default"}
		item["default"] = render(p.get("default"), doc)
		params.append(item)
	return {
		"key": action["key"],
		"label": action["label"],
		"primary": bool(action.get("primary")),
		"tone": action.get("tone", "default"),
		"confirm": action.get("confirm"),
		"params": params,
	}


# ───────────────────────── detail ─────────────────────────
def _assert_in_kind(spec, doc):
	"""Rows hidden by the kind's base filter (e.g. a Sales Invoice that is not a rent invoice) are not served."""
	for fieldname, op, value in spec.get("base_filters", []):
		if op == "=" and doc.get(fieldname) != value:
			frappe.throw(_("{0} {1} not found").format(_(spec["doctype"]), doc.name), frappe.DoesNotExistError)


@frappe.whitelist()
def get_document(kind, name):
	require_app()
	spec = get_kind(kind)
	doc = get_doc_checked(spec["doctype"], name)
	_assert_in_kind(spec, doc)
	meta = doc.meta

	fields = []
	for item in spec.get("fields", []):
		fieldname, label, fieldtype = item[0], item[1], item[2]
		value = doc.get(fieldname) if has_field(meta, fieldname) else None
		if value in (None, "") or (fieldtype == "Check" and not value and False):
			continue
		link_kind = item[3] if len(item) > 3 and item[3] in KINDS else None
		fields.append({"label": label, "type": fieldtype, "value": value, "to": f"/{link_kind}/{value}" if link_kind else None})

	tables = []
	for table in spec.get("tables", []):
		df = meta.get_field(table["field"])
		if not df:
			continue
		child_meta = frappe.get_meta(df.options)
		columns = [c for c in table["columns"] if has_field(child_meta, c[0])]
		tables.append(
			{
				"title": table["title"],
				"columns": [{"fieldname": c[0], "label": c[1], "fieldtype": c[2]} for c in columns],
				"rows": [{c[0]: row.get(c[0]) for c in columns} for row in doc.get(table["field"]) or []],
			}
		)

	totals = [
		{"label": label, "value": flt(doc.get(fieldname))}
		for fieldname, label in spec.get("totals", [])
		if has_field(meta, fieldname) and doc.get(fieldname) is not None
	]

	computed = []
	for c in spec.get("computed", []):
		if not frappe.has_permission(c["doctype"], "read"):
			continue
		value = 0
		if c.get("agg") == "count":
			value = count(c["doctype"], [[c["link_field"], "=", doc.name], *c.get("filters", [])])
		elif c["link_field"] == "name" and c["doctype"] == spec["doctype"]:
			value = flt(doc.get(c["field"]))
		else:
			agg = frappe.get_list(
				c["doctype"], filters=[[c["link_field"], "=", doc.name], *c.get("filters", [])], fields=[f"sum({c['field']}) as v"]
			)
			value = flt(agg[0].v) if agg else 0
		computed.append({"label": c["label"], "type": c.get("type", "Float"), "value": value})

	related = []
	for rel in spec.get("related", []):
		rspec = KINDS.get(rel["kind"])
		if not rspec or not frappe.has_permission(rspec["doctype"], "read"):
			continue
		rmeta = frappe.get_meta(rspec["doctype"])
		if not has_field(rmeta, rel["link_field"]):
			continue
		if rel["link_field"] in rspec.get("child_filters", {}):
			link_filter = ["name", "in", child_parents(rspec, rel["link_field"], doc.name)]
		else:
			link_filter = [rel["link_field"], "=", doc.name]
		rfilters = base_filters(rspec, rmeta) + [link_filter]
		rows = frappe.get_list(
			rspec["doctype"],
			filters=rfilters,
			fields=list_fields(rspec, rmeta),
			order_by="modified desc",
			limit_page_length=5,
		)
		if not rows and rel.get("hide_empty", True):
			continue
		related.append(
			{
				"title": rel["title"],
				"kind": rel["kind"],
				"link_field": rel["link_field"],
				"total": count(rspec["doctype"], rfilters),
				"rows": [row_of(rspec, r) for r in rows],
			}
		)

	submittable = bool(meta.is_submittable)
	actions = [public_action(doc, a) for a in spec.get("actions", []) + workflow_actions(spec, doc) if action_allowed(doc, a)]
	shortcuts = []
	for s in spec.get("shortcuts", []):
		target = KINDS.get(s["kind"])
		if not target or not _can_create(target) or not when_ok(doc, s.get("when")):
			continue
		shortcuts.append({"label": s["label"], "kind": s["kind"], "prefill": render_all(s.get("prefill"), doc)})

	editable = bool(spec.get("form")) and bool(doc.has_permission("write")) and (not submittable or cint(doc.docstatus) == 0)
	return {
		"kind": kind,
		"doctype": spec["doctype"],
		"name": doc.name,
		"title": title_of(spec, doc),
		"singular": spec["singular"],
		"status": status_of(spec, doc),
		"docstatus": cint(doc.docstatus),
		"date": doc.get(spec["date"]) if spec.get("date") else None,
		"currency": doc.get(spec["currency"]) if spec.get("currency") else None,
		"fields": fields,
		"tables": tables,
		"totals": totals,
		"computed": computed,
		"related": related,
		"actions": actions,
		"shortcuts": shortcuts,
		"permissions": {
			"can_edit": editable,
			"can_delete": bool(spec.get("form")) and bool(doc.has_permission("delete")) and cint(doc.docstatus) == 0,
			"can_submit": submittable and cint(doc.docstatus) == 0 and bool(doc.has_permission("submit")),
			"can_cancel": submittable and cint(doc.docstatus) == 1 and bool(doc.has_permission("cancel")),
		},
		"desk_url": desk_url(spec["doctype"], doc.name),
		"print_url": print_url(spec, doc),
	}


def print_url(spec, doc):
	"""Standard Frappe print view, with the kind's own print format when it has one."""
	from urllib.parse import quote

	if spec["doctype"] in ("Asset Handover", "Device Technical Report", "Device Asset"):  # our own page: bilingual, no print template involved
		return "/it-helpdesk-print?doctype={0}&name={1}".format(quote(spec["doctype"]), quote(doc.name))
	url = "/printview?doctype={0}&name={1}&no_letterhead=0".format(quote(spec["doctype"]), quote(doc.name))
	fmt = spec.get("print_format")
	if fmt and frappe.db.exists("Print Format", fmt):
		url += "&format=" + quote(fmt)
	return url


@frappe.whitelist()
def submit_document(kind, name):
	require_app()
	spec = get_kind(kind)
	doc = get_doc_checked(spec["doctype"], name, "submit")
	_assert_in_kind(spec, doc)
	doc.submit()
	return {"name": doc.name, "status": status_of(spec, doc)}


@frappe.whitelist()
def cancel_document(kind, name):
	require_app()
	spec = get_kind(kind)
	doc = get_doc_checked(spec["doctype"], name, "cancel")
	_assert_in_kind(spec, doc)
	doc.cancel()
	return {"name": doc.name, "status": status_of(spec, doc)}


# ───────────────────────── actions ─────────────────────────
def _result_name(result):
	if isinstance(result, str):
		return result
	if isinstance(result, dict):
		return result.get("name") or result.get("invoice") or result.get("sales_invoice") or result.get("lease") or result.get("vacancy")
	return None


def _message_values(result):
	values = {}
	if isinstance(result, dict):
		for k, v in result.items():
			values[k] = len(v) if isinstance(v, (list, tuple, dict)) else v
	return values


@frappe.whitelist()
def run_action(kind, name, action, params=None):
	"""A registry button: either set fields on the record (saved through the controller) or call a method."""
	require_app()
	spec = get_kind(kind)
	doc = get_doc_checked(spec["doctype"], name)
	_assert_in_kind(spec, doc)
	definition = next((a for a in spec.get("actions", []) + workflow_actions(spec, doc) if a["key"] == action), None)
	if not definition or not action_allowed(doc, definition):
		frappe.throw(_("Not permitted"), frappe.PermissionError)

	values = {}
	for p in definition.get("params", []):
		supplied = (parse(params, {}) or {}).get(p["name"])
		if supplied in (None, ""):
			supplied = render(p.get("default"), doc)
		if p.get("reqd") and supplied in (None, ""):
			frappe.throw(_("{0} is required").format(_(p["label"])))
		values[p["name"]] = supplied

	if definition.get("set"):
		doc.check_permission("write")
		for field, value in render_all(definition["set"], doc, values).items():
			doc.set(field, value)
		doc.save()
		return {"name": doc.name, "status": status_of(spec, doc), "message": definition.get("message"), "values": {}}

	args = render_all(definition["args"], doc, values)
	result = frappe.call(definition["method"], **args)
	# The message stays a template (translated in the browser); the values fill its {named} placeholders.
	out = {"name": doc.name, "message": definition.get("message"), "values": _message_values(result)}
	created = _result_name(result)
	target = definition.get("result")
	if target and created:
		out["result"] = {
			"kind": target.get("kind"),
			"doctype": target.get("doctype"),
			"name": created,
			"desk_url": desk_url(target["doctype"], created),
		}
	if isinstance(result, dict):
		out["detail"] = {k: v for k, v in result.items() if isinstance(v, (str, int, float))}
	return out


# ───────────────────────── forms ─────────────────────────
FILE_TYPES = ["Attach", "Attach Image"]


def _attach_one(doc, url, fieldname):
	if not url or not str(url).startswith(("/private/files/", "/files/")):
		return
	for name in frappe.get_all("File", filters={"file_url": url, "attached_to_doctype": ["is", "not set"]}, pluck="name", limit_page_length=1):
		frappe.db.set_value("File", name, {"attached_to_doctype": doc.doctype, "attached_to_name": doc.name, "attached_to_field": fieldname})


def attach_uploads(doc):
	"""Files uploaded from the form (files.upload) become attachments of the saved record, in its fields and its table rows."""
	for df in doc.meta.get("fields", {"fieldtype": ["in", FILE_TYPES]}):
		_attach_one(doc, doc.get(df.fieldname), df.fieldname)
	for tdf in doc.meta.get_table_fields():
		child_meta = frappe.get_meta(tdf.options)
		for row in doc.get(tdf.fieldname) or []:
			for df in child_meta.get("fields", {"fieldtype": ["in", FILE_TYPES]}):
				_attach_one(doc, row.get(df.fieldname), df.fieldname)


def _writable(meta, df, spec=None):
	"""Employees see neither the registry's staff_only fields nor fields of a permission level they cannot write."""
	if spec and not is_staff() and df.fieldname in (spec.get("form") or {}).get("staff_only", []):
		return False
	return cint(df.permlevel) in (meta.get_permlevel_access("write") or [0])


def _field_info(meta, fieldname, readonly_names=(), spec=None):
	df = meta.get_field(fieldname)
	if not df or df.fieldtype in SKIP_FIELDTYPES or df.fieldtype in ("Table", "Table MultiSelect") or df.hidden:
		return None
	if spec is not None and not _writable(meta, df, spec):
		return None
	info = {
		"fieldname": fieldname,
		"label": df.label or fieldname,
		"fieldtype": df.fieldtype,
		"reqd": cint(df.reqd),
		"read_only": cint(df.read_only) or fieldname in readonly_names,
		"description": df.description or None,
	}
	if df.fieldtype == "Select":
		info["options"] = [o for o in (df.options or "").split("\n")]
	elif df.fieldtype == "Link":
		info["options"] = df.options
		info["link_kind"] = kind_for_doctype(df.options)
	return info


@frappe.whitelist()
def get_form(kind, name=None, prefill=None):
	"""Structure and values of the create / edit form of a kind."""
	require_app()
	spec = get_kind(kind)
	form = spec.get("form")
	if not form or spec.get("no_create") and not name:
		frappe.throw(_("Not permitted"), frappe.PermissionError)
	meta = frappe.get_meta(spec["doctype"])
	readonly = set(form.get("readonly", [])) if name else set()

	sections = []
	for section in form["sections"]:
		if section.get("table"):  # a child table placed between the sections
			if meta.get_field(section["table"]):
				sections.append({"title": section["table"], "fields": [], "table": section["table"]})
			continue
		fields = [i for i in (_field_info(meta, f, readonly, spec) for f in section["fields"]) if i]
		if fields:
			sections.append({"title": section["title"], "fields": fields})

	tables = []
	for table in form.get("tables", []):
		df = meta.get_field(table["field"])
		if not df:
			continue
		child_meta = frappe.get_meta(df.options)
		columns = [i for i in (_field_info(child_meta, c) for c in table["columns"]) if i]
		tables.append({"fieldname": table["field"], "title": table["title"], "columns": columns})

	values = {}
	if name:
		doc = get_doc_checked(spec["doctype"], name, "write")
		_assert_in_kind(spec, doc)
		if meta.is_submittable and cint(doc.docstatus) != 0:
			frappe.throw(_("A submitted document cannot be edited"))
		for section in sections:
			for f in section["fields"]:
				values[f["fieldname"]] = doc.get(f["fieldname"])
		for table in tables:
			cols = [c["fieldname"] for c in table["columns"]]
			values[table["fieldname"]] = [{c: row.get(c) for c in cols} for row in doc.get(table["fieldname"]) or []]
	else:
		if not frappe.has_permission(spec["doctype"], "create"):
			frappe.throw(_("Not permitted"), frappe.PermissionError)
		for key, default in form.get("defaults", {}).items():
			values[key] = context_token(default)
		table_cols = {t["fieldname"]: t["columns"] for t in tables}
		for key, value in (parse(prefill, {}) or {}).items():
			if key in table_cols and table_cols[key]:
				# a single value fills the first column of one row; a list gives one row per value
				items = value if isinstance(value, list) else [value]
				values[key] = [{table_cols[key][0]["fieldname"]: v} for v in items if v not in (None, "")]
			elif meta.get_field(key):
				values[key] = value

	return {
		"kind": kind,
		"doctype": spec["doctype"],
		"singular": spec["singular"],
		"name": name,
		"sections": sections,
		"tables": tables,
		"values": values,
		"widgets": form.get("widgets", {}),
		"fill_from": form.get("fill_from", {}),
		"link_filters": form.get("link_filters", {}),
		"totals_from_items": form.get("totals_from_items"),
		"time_ends": form.get("time_ends", {}),
	}


def _allowed_fields(spec, editing=False):
	"""Fields the form may write. The registry's `readonly` fields are writable on create, locked when editing."""
	form = spec["form"]
	meta = frappe.get_meta(spec["doctype"])
	readonly = set(form.get("readonly", [])) if editing else set()
	fields = set()
	for section in form["sections"]:
		for f in section.get("fields", []):
			df = meta.get_field(f)
			if df and not cint(df.read_only) and f not in readonly and _writable(meta, df, spec):
				fields.add(f)
	tables = {}
	for table in form.get("tables", []):
		df = meta.get_field(table["field"])
		if df:
			child_meta = frappe.get_meta(df.options)
			tables[table["field"]] = {c for c in table["columns"] if child_meta.get_field(c) and not cint(child_meta.get_field(c).read_only)}
	return fields, tables


@frappe.whitelist()
def save_document(kind, values, name=None):
	"""Create (no name) or update (draft) a document from the form values."""
	require_app()
	spec = get_kind(kind)
	if not spec.get("form") or (spec.get("no_create") and not name):
		frappe.throw(_("Not permitted"), frappe.PermissionError)
	values = parse(values, {}) or {}
	fields, tables = _allowed_fields(spec, editing=bool(name))

	if name:
		doc = get_doc_checked(spec["doctype"], name, "write")
		_assert_in_kind(spec, doc)
		if doc.meta.is_submittable and cint(doc.docstatus) != 0:
			frappe.throw(_("A submitted document cannot be edited"))
	else:
		doc = frappe.new_doc(spec["doctype"])
		series = doc.meta.get_field("naming_series")
		if series and not doc.get("naming_series") and series.options:
			doc.naming_series = series.options.split("\n")[0]

	for field in fields:
		if field in values:
			value = values[field]
			doc.set(field, None if value == "" else value)
	for field, columns in tables.items():
		if field in values:
			doc.set(field, [])
			for row in values[field] or []:
				clean = {c: row.get(c) for c in columns if row.get(c) not in (None, "")}
				if clean:
					doc.append(field, clean)

	if name:
		doc.save()
	else:
		doc.insert()
	attach_uploads(doc)
	return {"name": doc.name, "status": status_of(spec, doc)}


@frappe.whitelist()
def delete_document(kind, name):
	require_app()
	spec = get_kind(kind)
	if not spec.get("form"):
		frappe.throw(_("Not permitted"), frappe.PermissionError)
	doc = get_doc_checked(spec["doctype"], name, "delete")
	_assert_in_kind(spec, doc)
	if cint(doc.docstatus) != 0:
		frappe.throw(_("Only a draft can be deleted"))
	frappe.delete_doc(spec["doctype"], name)
	return {"name": name}
