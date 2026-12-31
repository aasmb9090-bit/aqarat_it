"""Base data: device and ticket categories. Loading adds only what is missing."""

import frappe

# (name, tag prefix, useful life in years, inspection interval in days)
DEVICE_CATEGORIES = [
	("Laptop", "LTP", 4, 180), ("Desktop", "DSK", 5, 180), ("Monitor", "MON", 6, 365), ("Printer", "PRN", 5, 90),
	("Mobile Phone", "MOB", 3, 365), ("Tablet", "TAB", 3, 365), ("Server", "SRV", 6, 90), ("Network Equipment", "NET", 7, 180),
	("Projector", "PRJ", 6, 365), ("Accessory", "ACC", 3, 365),
]
# The departments of the company, in the order of the organisation chart.
DEPARTMENTS = [
	"الإدارة التنفيذية", "الإدارة العامة", "الإدارية", "إدارة التسويق و المبيعات", "إدارة العلاقات الحكومية", "الإدارة القانونية", "الإدارة المالية",
	"إدارة المحافظ الاستثمارية", "إدارة المشاريع", "إدارة المهندسين", "إدارة الافراغات", "إدارة تقنية المعلومات", "فرع المدينة المنورة", "فرع مكة المكرمة", "فرع الرياض",
]

# (Arabic name, English name, asset number prefix, logo file of public/images/companies)
COMPANIES = [
	("شركة عقارات للتطوير و التنمية", "Aqarat Development Company", "AQA", "aqarat.png"),
	("شركة أدار للخدمات العقارية", "Adaar Real Estate Services Company", "AD", "adaar.png"),
	("شركة السعودية للتطوير العقاري", "Saudi Real Estate Development Company", "SA", "saudi.png"),
	("شركة العيسائي للضيافة", "Alesayi Hospitality Company", "AH", "alesayi.png"),
]

DEPARTMENTS_EN = {
	"الإدارة التنفيذية": "Executive Management", "الإدارة العامة": "General Management", "الإدارية": "Administration", "إدارة التسويق و المبيعات": "Marketing and Sales",
	"إدارة العلاقات الحكومية": "Government Relations", "الإدارة القانونية": "Legal Department", "الإدارة المالية": "Finance Department",
	"إدارة المحافظ الاستثمارية": "Investment Portfolios", "إدارة المشاريع": "Projects Department", "إدارة المهندسين": "Engineers Department",
	"إدارة الافراغات": "Conveyancing Department", "إدارة تقنية المعلومات": "IT Department", "فرع المدينة المنورة": "Madinah Branch",
	"فرع مكة المكرمة": "Makkah Branch", "فرع الرياض": "Riyadh Branch",
}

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

DOCTYPES = {"Device Category": DEVICE_CATEGORIES, "Ticket Category": TICKET_CATEGORIES, "Help Desk Department": [(d,) for d in DEPARTMENTS], "Help Desk Company": [(c[0],) for c in COMPANIES]}


def counts():
	"""{doctype: (total offered, already present)} for the screen that offers to load them."""
	out = {}
	for dt, rows in DOCTYPES.items():
		present = sum(1 for r in rows if frappe.db.exists(dt, r[0]))
		out[dt] = (len(rows), present)
	return out


def load():
	"""Create the missing categories. Returns {doctype: number created}."""
	made = {"Device Category": 0, "Ticket Category": 0, "Help Desk Department": 0, "Help Desk Company": 0}
	for name, prefix, life, interval in DEVICE_CATEGORIES:
		if not frappe.db.exists("Device Category", name):
			frappe.get_doc({"doctype": "Device Category", "category_name": name, "tag_prefix": prefix, "useful_life_years": life, "inspection_interval_days": interval}).insert(ignore_permissions=True)
			made["Device Category"] += 1
	for name, sla, priority in TICKET_CATEGORIES:
		if not frappe.db.exists("Ticket Category", name):
			frappe.get_doc({"doctype": "Ticket Category", "category_name": name, "sla_hours": sla, "default_priority": priority}).insert(ignore_permissions=True)
			made["Ticket Category"] += 1
	for name, english, code, logo in COMPANIES:
		url = "/assets/aqarat_it/images/companies/" + logo
		if not frappe.db.exists("Help Desk Company", name):
			frappe.get_doc({"doctype": "Help Desk Company", "company_name": name, "name_en": english, "short_code": code, "logo": url}).insert(ignore_permissions=True)
			made["Help Desk Company"] += 1
		elif not frappe.db.get_value("Help Desk Company", name, "logo"):
			frappe.db.set_value("Help Desk Company", name, "logo", url)
	for name in DEPARTMENTS:
		if not frappe.db.exists("Help Desk Department", name):
			frappe.get_doc({"doctype": "Help Desk Department", "department_name": name, "name_en": DEPARTMENTS_EN.get(name)}).insert(ignore_permissions=True)
			made["Help Desk Department"] += 1
	for name, english in DEPARTMENTS_EN.items():
		if frappe.db.exists("Help Desk Department", name) and not frappe.db.get_value("Help Desk Department", name, "name_en"):
			frappe.db.set_value("Help Desk Department", name, "name_en", english)
	for dt in ("Device Category", "Ticket Category"):
		for name in frappe.get_all(dt, filters={"name_ar": ["is", "not set"]}, pluck="name", limit_page_length=0):
			if name in ARABIC:
				frappe.db.set_value(dt, name, "name_ar", ARABIC[name])
	frappe.db.commit()
	return made
