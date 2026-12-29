"""aqarat_it.app_api.meta - boot data, lookups for the form pickers and global search."""

import frappe
from frappe import _
from frappe.utils import nowdate

from aqarat_it.access import can_settings, is_manager, is_staff, require_app
from aqarat_it.api.security import capabilities_of, level_of
from aqarat_it.directory import arabic_names, english_names, user_photo
from aqarat_it.app_api.common import default_company, parse
from aqarat_it.app_api.documents import (
	base_filters,
	get_kind,
	groups_config,
	has_field,
	kinds_config,
	kind_for_doctype,
	list_fields,
	row_of,
)
from aqarat_it.registry import KINDS, LOOKUPS, NAV_EXTRA


@frappe.whitelist()
def bootstrap():
	require_app()
	user = frappe.session.user
	company = default_company()
	return {
		"today": nowdate(),
		"user": {
			"name": user,
			"full_name": frappe.utils.get_fullname(user),
			"is_manager": bool(is_manager()),
			"is_staff": bool(is_staff()),
			"level": level_of(),
			"capabilities": capabilities_of(),
			"can_settings": bool(can_settings()),
			"image": user_photo(user),
		},
		"lang": frappe.local.lang,
		"names_ar": arabic_names(),
		"names_en": english_names(),
		"defaults": {
			"company": company,
			"currency": (frappe.get_cached_value("Company", company, "default_currency") if company and frappe.db.exists("DocType", "Company") else None)
			or frappe.defaults.get_global_default("currency")
			or "SAR",
		},
		"groups": groups_config(),
		"kinds": kinds_config(),
		"nav_extra": NAV_EXTRA,
	}


def _label_fields(doctype):
	"""(fields to read, label function) for a doctype used in a picker."""
	meta = frappe.get_meta(doctype)
	title = meta.title_field if meta.title_field and meta.get_field(meta.title_field) else None
	fields = ["name"] + ([title] if title and title != "name" else [])

	def label(row):
		if title and row.get(title) and row.get(title) != row.get("name"):
			return f"{row.get('name')} — {row.get(title)}"
		return row.get("name")

	return fields, label, title


def _picker(doctype):
	"""Which doctypes a picker may search: the kinds of this app and the registry LOOKUPS."""
	kind = kind_for_doctype(doctype)
	if kind:
		spec = KINDS[kind]
		meta = frappe.get_meta(doctype)
		return {
			"filters": base_filters(spec, meta),
			"allowed": {k: v for k, v in (spec.get("lookup_filters") or {}).items() if has_field(meta, v)},
			"search": [f for f in spec["search"] if has_field(meta, f)],
		}
	if doctype in LOOKUPS:
		return {"filters": LOOKUPS[doctype]["filters"], "allowed": LOOKUPS[doctype]["allowed"], "search": None}
	return None


@frappe.whitelist()
def lookup(doctype, txt=None, filters=None):
	"""Typeahead options for the pickers: [{value, label}] (<= 12)."""
	require_app()
	spec = _picker(doctype)
	if spec is None:
		frappe.throw(_("Unsupported lookup {0}").format(doctype), frappe.ValidationError)
	fields, label, title = _label_fields(doctype)
	conditions = list(spec["filters"])
	for key, value in (parse(filters, {}) or {}).items():
		field = spec["allowed"].get(key)
		if field and value:
			conditions.append([field, "=", value])
	txt = (txt or "").strip()
	search_fields = spec["search"] or (["name"] + ([title] if title else []))
	or_filters = [[f, "like", f"%{txt}%"] for f in search_fields] if txt else None
	rows = frappe.get_list(doctype, filters=conditions, or_filters=or_filters, fields=fields, limit_page_length=12, order_by="modified desc")
	return [{"value": r.name, "label": label(r)} for r in rows]


@frappe.whitelist()
def label_for(doctype, name):
	require_app()
	if not name or _picker(doctype) is None:
		return None
	fields, label, _t = _label_fields(doctype)
	rows = frappe.get_list(doctype, filters={"name": name}, fields=fields, limit_page_length=1)
	return label(rows[0]) if rows else None


@frappe.whitelist()
def link_values(kind, field, value):
	"""Values copied from a picked record into the form (registry form.fill_from), e.g. lease -> property, tenant, rent."""
	require_app()
	spec = get_kind(kind)
	mapping = (spec.get("form") or {}).get("fill_from", {}).get(field)
	if not mapping or not value:
		return {}
	meta = frappe.get_meta(spec["doctype"])
	df = meta.get_field(field)
	if not df or df.fieldtype != "Link":
		return {}
	doc = frappe.get_doc(df.options, value)
	doc.check_permission("read")
	return {target: doc.get(source) for target, source in mapping.items() if doc.get(source) is not None}


@frappe.whitelist()
def search(query):
	"""Global search across the documents of this app (<= 4 each)."""
	require_app()
	query = (query or "").strip()
	if len(query) < 2:
		return {"groups": []}
	like = f"%{query}%"
	groups = []
	for kind, spec in KINDS.items():
		if not frappe.has_permission(spec["doctype"], "read"):
			continue
		meta = frappe.get_meta(spec["doctype"])
		rows = frappe.get_list(
			spec["doctype"],
			filters=base_filters(spec, meta),
			or_filters=[[f, "like", like] for f in spec["search"] if has_field(meta, f)],
			fields=list_fields(spec, meta),
			limit_page_length=4,
			order_by="modified desc",
		)
		if rows:
			groups.append({"kind": kind, "title": spec["title"], "rows": [row_of(spec, r) for r in rows]})
	return {"groups": groups}


@frappe.whitelist(methods=["POST"])
def set_language(lang):
	"""The app's language switch also sets the user's language, so messages, e-mails and printouts follow it."""
	require_app()
	if lang not in ("ar", "en"):
		frappe.throw(_("Unsupported language."))
	if frappe.db.get_value("User", frappe.session.user, "language") != lang:
		frappe.db.set_value("User", frappe.session.user, "language", lang)
		frappe.clear_cache(user=frappe.session.user)
	return {"lang": lang}
