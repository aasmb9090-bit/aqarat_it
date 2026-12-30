"""/it-helpdesk-print?doctype=Asset Handover&name=HND-2026-00001 - the receipt / report of a document, ready to print.

The page opens the browser's print dialog by itself; "Save as PDF" there makes the PDF.
"""

from urllib.parse import quote

import frappe
from frappe import _

from aqarat_it import printing

no_cache = 1


def get_context(context):
	if frappe.session.user == "Guest":
		frappe.local.flags.redirect_location = "/login?redirect-to=" + quote(frappe.request.full_path)
		raise frappe.Redirect
	doctype = frappe.form_dict.get("doctype")
	name = frappe.form_dict.get("name")
	if doctype not in printing.BUILDERS or not name:
		frappe.throw(_("This change is not allowed."), frappe.PermissionError)
	doc = frappe.get_doc(doctype, name)
	doc.check_permission("read")
	context.no_cache = 1
	context.title = name
	context.body_html = printing.html_of(doc)
	return context
