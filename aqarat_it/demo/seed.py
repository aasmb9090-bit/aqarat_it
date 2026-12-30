"""Sample data for evaluating the help desk: categories are base data; this adds devices, tickets, handovers, reports,
requests and FAQ. Every record it creates is remembered (doctype -> names) so removing it touches nothing else.

bench --site SITE execute aqarat_it.demo.seed.run_load
bench --site SITE execute aqarat_it.demo.seed.run_remove
"""

import json

import frappe
from frappe.utils import add_days, add_to_date, now_datetime, nowdate

KEY = "aqarat_it_demo_records"
STATE_KEY = "aqarat_it_demo_state"
# Deleted in this order (what depends on others first).
ORDER = ["Asset Handover", "Device Technical Report", "Support Ticket", "Hardware Request", "Access Request", "Help Desk Question", "Service Contract", "Device Asset", "Service Vendor"]


# ───────────────────────── state ─────────────────────────
def get_state():
	raw = frappe.cache().get_value(STATE_KEY)
	return json.loads(raw) if raw else {"state": "idle", "message": ""}


def set_state(state, message=""):
	frappe.cache().set_value(STATE_KEY, json.dumps({"state": state, "message": message, "at": str(now_datetime())}))


def _records():
	raw = frappe.db.get_default(KEY)
	return json.loads(raw) if raw else {}


def _save_records(rec):
	frappe.db.set_default(KEY, json.dumps(rec))
	frappe.db.commit()


def status():
	rec = _records()
	counts = {dt: len([n for n in names if frappe.db.exists(dt, n)]) for dt, names in rec.items()}
	counts = {k: v for k, v in counts.items() if v}
	return {"loaded": bool(counts), "total": sum(counts.values()), "counts": counts}


# ───────────────────────── data ─────────────────────────
def _people():
	users = frappe.get_all("User", filters={"enabled": 1, "user_type": "System User", "name": ["not in", ["Administrator", "Guest"]]}, pluck="name", limit_page_length=6)
	return users or ["Administrator"]


ASSETS = [
	# tag, name, category, brand, model, serial, cost, os, cpu, ram, storage, dept, years of warranty left (can be negative)
	("LTP-0001", "Laptop - Finance 01", "Laptop", "Dell", "Latitude 5440", "DL5440A01", 4200, "Windows 11 Pro", "Intel Core i7-1355U", 16, 512, "Finance", 1.5),
	("LTP-0002", "Laptop - Sales 02", "Laptop", "Lenovo", "ThinkPad T14 Gen 4", "LT14G4B02", 4600, "Windows 11 Pro", "AMD Ryzen 7 PRO", 16, 512, "Sales", 0.1),
	("LTP-0003", "Laptop - Management 03", "Laptop", "Apple", "MacBook Air 13 M2", "MBA13M203", 5200, "macOS 14", "Apple M2", 16, 512, "Management", 2.0),
	("DSK-0001", "Desktop - Reception", "Desktop", "HP", "EliteDesk 800 G9", "HP800G901", 3100, "Windows 11 Pro", "Intel Core i5-12500", 16, 256, "Administration", -0.3),
	("MON-0001", "Monitor 27in - Finance", "Monitor", "Dell", "P2723QE", "DP2723Q01", 1300, "", "", 0, 0, "Finance", 2.5),
	("PRN-0001", "Printer - Floor 2", "Printer", "HP", "LaserJet Pro M428", "HPM428F201", 1800, "", "", 0, 0, "Administration", 0.5),
	("NET-0001", "Core Switch - Server Room", "Network Equipment", "Cisco", "Catalyst 9200", "CSC9200S01", 14500, "IOS XE", "", 0, 0, "IT", 3.0),
	("MOB-0001", "iPhone - Field Team", "Mobile Phone", "Apple", "iPhone 14", "IP14FT001", 3300, "iOS 17", "", 6, 128, "Operations", 0.8),
]


def _make(doctype, values, rec, submit=False):
	doc = frappe.get_doc({"doctype": doctype, **values})
	doc.insert(ignore_permissions=True)
	if submit:
		doc.submit()
	rec.setdefault(doctype, []).append(doc.name)
	return doc


def base_data_company():
	from aqarat_it.base_data import COMPANIES

	return COMPANIES[0][0]


def run_load():
	frappe.flags.in_demo = True
	rec = _records()
	try:
		set_state("loading", "categories")
		from aqarat_it import base_data

		base_data.load()
		people = _people()
		me = people[0]

		set_state("loading", "vendors")
		for vname, vtype, contact, phone, city in (
			("Jarir Business", "Hardware Supplier", "Sales Desk", "920000089", "Jeddah"),
			("Gulf Network Partners", "Network and Telecom", "Khalid Support", "0126000000", "Jeddah"),
			("TechCare Maintenance", "Maintenance and Support", "Service Desk", "0112000000", "Riyadh"),
		):
			if not frappe.db.exists("Service Vendor", vname):
				_make("Service Vendor", {"vendor_name": vname, "vendor_type": vtype, "contact_person": contact, "phone": phone, "city": city, "status": "Active"}, rec)

		set_state("loading", "devices")
		assets = []
		for tag, name, cat, brand, model, serial, cost, os_, cpu, ram, storage, dept, warranty_years in ASSETS:
			if frappe.db.exists("Device Asset", {"asset_tag": tag}):
				continue
			from aqarat_it.directory import ensure_department

			ensure_department(dept)
			assets.append(_make("Device Asset", {
				"company": base_data_company(), "asset_tag": tag, "asset_name": name, "asset_category": cat, "brand": brand, "model": model, "serial_no": serial, "purchase_cost": cost,
				"purchase_date": add_days(nowdate(), -365), "warranty_expiry": add_days(nowdate(), int(warranty_years * 365)), "vendor": "Jarir Business" if cat != "Network Equipment" else "Gulf Network Partners",
				"operating_system": os_, "cpu": cpu, "ram_gb": ram, "storage_gb": storage, "department": dept, "location": "Jeddah HQ", "status": "In Stock",
				"next_inspection_date": add_days(nowdate(), 10 if tag == "LTP-0001" else 120),
			}, rec))

		set_state("loading", "contracts")
		if assets:
			_make("Service Contract", {"contract_title": "Laptop maintenance and support", "contract_type": "Maintenance and Support", "vendor": "TechCare Maintenance",
				"contract_no": "TC-2026-114", "status": "Active", "start_date": add_days(nowdate(), -200), "end_date": add_days(nowdate(), 165), "contract_value": 36000,
				"billing_cycle": "Quarterly", "contract_owner": me, "assets": [{"asset": a.name} for a in assets[:3]]}, rec)
			_make("Service Contract", {"contract_title": "Internet line - head office", "contract_type": "Internet and Telecom", "vendor": "Gulf Network Partners",
				"contract_no": "GNP-77", "status": "Active", "start_date": add_days(nowdate(), -340), "end_date": add_days(nowdate(), 25), "contract_value": 54000,
				"billing_cycle": "Monthly", "contract_owner": me}, rec)
			_make("Service Contract", {"contract_title": "Antivirus licences (50 users)", "contract_type": "Software License", "vendor": "Jarir Business",
				"status": "Active", "start_date": add_days(nowdate(), -400), "end_date": add_days(nowdate(), -10), "contract_value": 9500, "billing_cycle": "Annual", "contract_owner": me}, rec)

		set_state("loading", "handovers")
		for i, a in enumerate(assets[:3]):
			_make("Asset Handover", {"handover_type": "Issue", "assets": [{"asset": a.name, "condition": "New"}], "employee": people[i % len(people)], "handover_date": add_days(nowdate(), -30 + i),
				"accessories": "Charger, carrying bag", "acknowledged": 1, "delivered_by": me}, rec, submit=True)
		if len(assets) > 4:
			_make("Asset Handover", {"handover_type": "Issue", "assets": [{"asset": assets[3].name, "condition": "Good"}, {"asset": assets[4].name, "condition": "Good"}], "employee": people[-1], "handover_date": add_days(nowdate(), -90), "accessories": "Keyboard, mouse", "acknowledged": 1}, rec, submit=True)
			_make("Asset Handover", {"handover_type": "Return", "assets": [{"asset": assets[3].name, "condition": "Fair", "notes": "Keyboard worn"}], "employee": people[-1], "handover_date": add_days(nowdate(), -5), "delivered_by": me}, rec, submit=True)

		set_state("loading", "technical reports")
		if assets:
			_make("Device Technical Report", {"asset": assets[0].name, "report_type": "Inspection", "result": "Healthy", "report_date": add_days(nowdate(), -20), "technician": me,
				"operating_system": "Windows 11 Pro 23H2", "cpu": "Intel Core i7-1355U", "ram_gb": 16, "storage_gb": 512, "disk_health_pct": 96, "battery_health_pct": 91,
				"antivirus_status": "Protected", "last_patch_date": add_days(nowdate(), -12), "disk_encrypted": 1, "findings": "<p>No issues found.</p>", "actions_taken": "<p>Updated BIOS and drivers.</p>"}, rec)
		if len(assets) > 1:
			_make("Device Technical Report", {"asset": assets[1].name, "report_type": "Repair", "result": "Needs Attention", "report_date": add_days(nowdate(), -8), "technician": me,
				"disk_health_pct": 71, "battery_health_pct": 58, "antivirus_status": "Outdated", "findings": "<p>Battery capacity below 60%. Antivirus signatures out of date.</p>",
				"actions_taken": "<p>Antivirus updated. Battery replacement recommended.</p>", "recommendations": "Replace the battery within 30 days.", "labor_cost": 80,
				"parts": [{"part_name": "Laptop battery", "quantity": 1, "unit_cost": 320}], "downtime_hours": 3}, rec)
		if len(assets) > 3:
			_make("Device Technical Report", {"asset": assets[3].name, "report_type": "Diagnostic", "result": "Faulty", "report_date": add_days(nowdate(), -4), "technician": me,
				"disk_health_pct": 38, "findings": "<p>Disk reports reallocated sectors; the device is unreliable.</p>", "recommendations": "Replace the disk and reinstall.",
				"parts": [{"part_name": "SSD 512GB", "quantity": 1, "unit_cost": 260}], "labor_cost": 120}, rec)

		set_state("loading", "tickets")
		tickets = [
			("Cannot connect to the office Wi-Fi", "Network and Internet", "High", "Open", None, "My laptop shows 'no internet' on the office network since this morning."),
			("Outlook keeps asking for the password", "E-mail and Accounts", "Medium", "In Progress", me, "Outlook asks for my password every few minutes."),
			("Printer on floor 2 is offline", "Printing", "Low", "Waiting for User", me, "The shared printer is not responding."),
			("Request for a second monitor", "Hardware", "Low", "Resolved", me, "I would like a second monitor for my workstation."),
			("VPN not working from home", "Network and Internet", "Critical", "Open", None, "VPN fails with error 809 for the whole team."),
			("Install Adobe Acrobat Pro", "Software", "Medium", "Closed", me, "Please install Acrobat Pro on my laptop."),
		]
		for i, (subject, category, priority, status_, assignee, text) in enumerate(tickets):
			values = {"subject": subject, "category": category, "priority": priority, "requester": people[i % len(people)], "description": "<p>%s</p>" % text,
				"opened_on": add_to_date(now_datetime(), days=-i, hours=-i)}
			if assignee and status_ != "Open":
				values["assigned_to"] = assignee
			if status_ in ("Resolved", "Closed"):
				values["status"] = status_
				values["resolution"] = "<p>Done. Please contact IT if the problem returns.</p>"
			else:
				values["status"] = status_
			if assets and i == 1:
				values["asset"] = assets[0].name
			_make("Support Ticket", values, rec)

		set_state("loading", "requests")
		_make("Hardware Request", {"request_type": "New", "item_description": "Laptop for a new employee (Finance)", "asset_category": "Laptop", "quantity": 1,
			"requester": people[0], "justification": "New hire starting next week.", "needed_by": add_days(nowdate(), 7), "priority": "High"}, rec)
		_make("Hardware Request", {"request_type": "Accessory", "item_description": "Wireless keyboard and mouse", "asset_category": "Accessory", "quantity": 2,
			"requester": people[-1], "justification": "Current ones are damaged."}, rec)
		_make("Access Request", {"system_name": "ERP - Finance module", "access_type": "Grant", "permission_level": "Accounts User", "requester": people[0],
			"justification": "Joined the finance team."}, rec)
		_make("Access Request", {"system_name": "Shared drive \\\\fileserver\\Legal", "access_type": "Revoke", "requester": people[-1], "justification": "Moved to another department."}, rec)

		set_state("loading", "FAQ")
		faqs = [
			("How do I reset my password?", "كيف أعيد تعيين كلمة المرور؟", "<p>Use the self-service portal, or open a ticket in the <b>E-mail and Accounts</b> category. IT will never ask for your password.</p>",
			 "<p>استخدم بوابة الخدمة الذاتية أو افتح تذكرة ضمن فئة <b>البريد والحسابات</b>. لن يطلب منك فريق تقنية المعلومات كلمة المرور أبدًا.</p>"),
			("How do I request a new device?", "كيف أطلب جهازًا جديدًا؟", "<p>Open <b>Hardware Request</b> from the home page, describe what you need and why. You will be notified when it is decided.</p>",
			 "<p>افتح <b>طلب أجهزة</b> من الصفحة الرئيسية وصف ما تحتاجه وسبب الحاجة. ستصلك رسالة عند اتخاذ القرار.</p>"),
			("What should I do when I receive a device?", "ماذا أفعل عند استلام جهاز؟", "<p>Check the device and accessories against the handover receipt, then confirm and sign it. Report any damage immediately.</p>",
			 "<p>تحقق من الجهاز وملحقاته مقابل سند الاستلام ثم أكّد الاستلام ووقّعه. أبلغ فورًا عن أي ضرر.</p>"),
			("How do I return a device?", "كيف أعيد جهازًا؟", "<p>Bring it to the IT desk with its accessories. IT will record a return handover and give you a receipt.</p>",
			 "<p>أحضره إلى مكتب الدعم الفني مع ملحقاته. سيسجّل الفريق استلام الإرجاع ويسلّمك سندًا.</p>"),
			("My device is slow. What can I try first?", "جهازي بطيء. ماذا أجرّب أولًا؟", "<p>Restart it, close unused applications and check that updates are installed. If it is still slow, open a ticket.</p>",
			 "<p>أعد تشغيله وأغلق التطبيقات غير المستخدمة وتأكد من تثبيت التحديثات. إن بقي بطيئًا افتح تذكرة.</p>"),
		]
		for i, (qe, qa, ae, aa) in enumerate(faqs):
			_make("Help Desk Question", {"question_en": qe, "question_ar": qa, "answer_en": ae, "answer_ar": aa, "sort_order": i, "is_published": 1}, rec)

		_save_records(rec)
		set_state("idle", "")
	except Exception:
		frappe.db.rollback()
		_save_records(rec)  # keep what was created so far removable
		frappe.log_error(frappe.get_traceback(), "Aqarat IT demo load")
		set_state("idle", "")
		raise
	finally:
		frappe.flags.in_demo = False


def run_remove():
	rec = _records()
	try:
		for dt in ORDER:
			set_state("removing", dt)
			for name in reversed(rec.get(dt, [])):
				if not frappe.db.exists(dt, name):
					continue
				doc = frappe.get_doc(dt, name)
				if doc.docstatus == 1:
					doc.cancel()
				frappe.delete_doc(dt, name, force=True, ignore_permissions=True)
		_save_records({})
		frappe.db.commit()
	finally:
		set_state("idle", "")
