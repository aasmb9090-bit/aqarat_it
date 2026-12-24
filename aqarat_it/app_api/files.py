"""aqarat_it.app_api.files - uploads for Attach / Attach Image fields of the web forms (vendor logo, invoices, bank letter, photos).

The file is stored as a private File and its URL goes into the field; when the record is saved the File is attached to it
(see documents.attach_uploads), so it is deleted with the record and follows its permissions.
"""

import os

import frappe
from frappe import _

from aqarat_it.access import is_staff, require_app

MAX_BYTES = 10 * 1024 * 1024
ALLOWED = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".pdf", ".doc", ".docx", ".xls", ".xlsx", ".csv", ".txt"}


@frappe.whitelist(methods=["POST"])
def upload():
	require_app()
	if not is_staff():
		frappe.throw(_("You are not permitted to perform this action."), frappe.PermissionError)
	file = frappe.request.files.get("file")
	if not file or not file.filename:
		frappe.throw(_("Choose a file."))
	name = os.path.basename(file.filename)
	if os.path.splitext(name)[1].lower() not in ALLOWED:
		frappe.throw(_("This file type is not allowed."))
	content = file.stream.read()
	if len(content) > MAX_BYTES:
		frappe.throw(_("The file is larger than 10 MB."))
	doc = frappe.get_doc({"doctype": "File", "file_name": name, "content": content, "is_private": 1})
	doc.save(ignore_permissions=True)
	return {"file_url": doc.file_url, "file_name": doc.file_name}
