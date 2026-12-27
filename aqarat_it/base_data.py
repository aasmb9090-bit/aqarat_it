"""Base data: device and ticket categories. Loading adds only what is missing."""

import frappe

# (name, tag prefix, useful life in years, inspection interval in days)
DEVICE_CATEGORIES = [
	("Laptop", "LTP", 4, 180), ("Desktop", "DSK", 5, 180), ("Monitor", "MON", 6, 365), ("Printer", "PRN", 5, 90),
	("Mobile Phone", "MOB", 3, 365), ("Tablet", "TAB", 3, 365), ("Server", "SRV", 6, 90), ("Network Equipment", "NET", 7, 180),
	("Projector", "PRJ", 6, 365), ("Accessory", "ACC", 3, 365),
]
# (name, resolution target in hours, default priority)
TICKET_CATEGORIES = [
	("Hardware", 24, "Medium"), ("Software", 24, "Medium"), ("Network and Internet", 8, "High"), ("E-mail and Accounts", 8, "High"),
	("Printing", 24, "Low"), ("Phones and Telephony", 24, "Medium"), ("Security", 4, "Critical"), ("Other", 48, "Low"),
]

# Arabic names of the base data (shown when the app is in Arabic)
ARABIC = {
	"Laptop": "حاسب محمول", "Desktop": "حاسب مكتبي", "Monitor": "شاشة", "Printer": "طابعة", "Mobile Phone": "هاتف جوال", "Tablet": "جهاز لوحي", "Server": "خادم",
	"Network Equipment": "معدات الشبكة", "Projector": "جهاز عرض", "Accessory": "ملحقات",
	"Hardware": "الأجهزة", "Software": "البرامج", "Network and Internet": "الشبكة والإنترنت", "E-mail and Accounts": "البريد والحسابات", "Printing": "الطباعة",
	"Phones and Telephony": "الهواتف والاتصالات", "Security": "الأمن", "Other": "أخرى",
}

DOCTYPES = {"Device Category": DEVICE_CATEGORIES, "Ticket Category": TICKET_CATEGORIES}


def counts():
	"""{doctype: (total offered, already present)} for the screen that offers to load them."""
	out = {}
	for dt, rows in DOCTYPES.items():
		present = sum(1 for r in rows if frappe.db.exists(dt, r[0]))
		out[dt] = (len(rows), present)
	return out


def load():
	"""Create the missing categories. Returns {doctype: number created}."""
	made = {"Device Category": 0, "Ticket Category": 0}
	for name, prefix, life, interval in DEVICE_CATEGORIES:
		if not frappe.db.exists("Device Category", name):
			frappe.get_doc({"doctype": "Device Category", "category_name": name, "tag_prefix": prefix, "useful_life_years": life, "inspection_interval_days": interval}).insert(ignore_permissions=True)
			made["Device Category"] += 1
	for name, sla, priority in TICKET_CATEGORIES:
		if not frappe.db.exists("Ticket Category", name):
			frappe.get_doc({"doctype": "Ticket Category", "category_name": name, "sla_hours": sla, "default_priority": priority}).insert(ignore_permissions=True)
			made["Ticket Category"] += 1
	for dt in ("Device Category", "Ticket Category"):
		for name in frappe.get_all(dt, filters={"name_ar": ["is", "not set"]}, pluck="name", limit_page_length=0):
			if name in ARABIC:
				frappe.db.set_value(dt, name, "name_ar", ARABIC[name])
	frappe.db.commit()
	return made
