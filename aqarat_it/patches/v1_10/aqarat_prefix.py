"""The asset numbers of Aqarat start with AQA (AQA-DSK-0001): the company's prefix was AQ."""

import frappe


def execute():
	name = "شركة عقارات للتطوير و التنمية"
	if frappe.db.exists("Help Desk Company", name) and frappe.db.get_value("Help Desk Company", name, "short_code") == "AQ" and not frappe.db.exists("Help Desk Company", {"short_code": "AQA"}):
		frappe.db.set_value("Help Desk Company", name, "short_code", "AQA")
		frappe.db.commit()
