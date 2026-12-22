"""aqarat_it.app_api.helpdesk - the employee-facing pages: FAQ and Contact IT."""

import frappe
from frappe import _

from aqarat_it.access import require_app


def _is_arabic():
	return (frappe.local.lang or "en").startswith("ar")


@frappe.whitelist()
def contact_info():
	"""Support contact details and the notice shown before submitting a ticket (Help Desk Settings)."""
	require_app()
	s = frappe.get_cached_doc("Help Desk Settings")
	return {
		"email": s.support_email,
		"phone": s.support_phone,
		"whatsapp": s.whatsapp,
		"working_hours": s.working_hours,
		"location": s.location,
		"notice": {"en": s.notice_en, "ar": s.notice_ar},
	}


@frappe.whitelist()
def faq_list(search=None):
	"""Published questions with both languages; the browser shows the one of the interface language."""
	require_app()
	rows = frappe.get_list(
		"Help Desk Question",
		filters={"is_published": 1},
		fields=["name", "category", "question_en", "question_ar", "answer_en", "answer_ar", "sort_order"],
		order_by="sort_order asc, modified desc",
		limit_page_length=500,
	)
	term = (search or "").strip().lower()
	if term:
		rows = [r for r in rows if term in " ".join(str(r.get(k) or "") for k in ("question_en", "question_ar", "answer_en", "answer_ar")).lower()]
	return rows
