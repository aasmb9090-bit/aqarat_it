"""The Print Formats of the handover and the technical report only call the app's own builder (aqarat_it.printing).

Older versions held a long template that failed in Frappe's print sandbox; make sure the stored copy is the short one.
"""

import frappe

FORMATS = {
	"Aqarat IT - Handover Receipt": "{{ handover_receipt(doc) | safe }}",
	"Aqarat IT - Technical Report": "{{ technical_report(doc) | safe }}",
	"Aqarat IT - Asset Card": "{{ asset_card(doc) | safe }}",
}


def execute():
	for name, html in FORMATS.items():
		if frappe.db.exists("Print Format", name):
			frappe.db.set_value("Print Format", name, "html", html, update_modified=False)
	frappe.db.commit()
