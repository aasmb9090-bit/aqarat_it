"""Assets, handovers and technical reports now belong to a company. Records made before that go to the first company
(Aqarat); change them in Desk or the web app if some belong to another one."""

import frappe


def execute():
	from aqarat_it import base_data

	base_data.load()
	default = base_data.COMPANIES[0][0]
	frappe.db.sql("update `tabDevice Asset` set company = %s where ifnull(company, '') = ''", default)
	frappe.db.sql("update `tabAsset Handover` h join `tabDevice Asset` a on a.name = h.asset set h.company = a.company where ifnull(h.company, '') = ''")
	frappe.db.sql("update `tabDevice Technical Report` r join `tabDevice Asset` a on a.name = r.asset set r.company = a.company where ifnull(r.company, '') = ''")
	frappe.db.commit()
	for dt in ("Device Asset", "Asset Handover", "Device Technical Report"):
		frappe.db.sql(f"update `tab{dt}` d join `tabHelp Desk Company` c on c.name = d.company set d.company_logo = c.logo where ifnull(d.company_logo, '') = ''")
	frappe.db.commit()
