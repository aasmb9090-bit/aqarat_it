"""Printable receipts: the handover receipt and the technical report, bilingual (Arabic and English).

The HTML is built here, in Python, and every value is escaped; the Print Format records and the page /it-helpdesk-print only
show it. That keeps printing independent of what Frappe's print templates allow.
"""

import base64
import mimetypes
import os

import frappe
from frappe.utils import escape_html as esc

from aqarat_it.hijri import both_dates

CSS = """<style>
.aq{font-family:'Segoe UI',Tahoma,Arial,sans-serif;color:#1c2733;font-size:12px;line-height:1.5}
.aq .hd{display:flex;justify-content:space-between;align-items:flex-end;border-bottom:3px solid #6b3fa0;padding-bottom:8px;margin-bottom:14px}
.aq .hd h1{margin:0;font-size:20px;color:#6b3fa0}.aq .co{display:flex;align-items:center;gap:10px}.aq .co img{max-height:64px;max-width:150px;object-fit:contain}.aq .sub{color:#5c6b7a;font-size:11px}
.aq table{width:100%;border-collapse:collapse;margin-bottom:12px}
.aq td,.aq th{border:1px solid #ccd3dc;padding:6px 8px;vertical-align:top;text-align:start}
.aq th{background:#f1ecf7;font-weight:600}
.aq .k{width:24%;background:#f1ecf7;font-weight:600}
.aq .bi{display:block;color:#5c6b7a;font-weight:400;font-size:10px}
.aq .terms{font-size:11px;color:#3a4756;border:1px dashed #ccd3dc;padding:8px;margin:10px 0}
.aq .sig{display:flex;gap:24px;margin-top:28px}.aq .sig div{flex:1;border-top:1px solid #1c2733;padding-top:4px;min-height:60px}
.aq .sig img{max-height:70px;display:block}.aq .t{color:#5c6b7a;font-size:10px}
.aq .stamp{margin-top:14px;font-size:10px;color:#5c6b7a}
</style>"""

TYPES = {"Issue": ("Issue", "تسليم جهاز"), "Return": ("Return", "استلام جهاز (إرجاع)")}
CONDITIONS = {"New": ("New", "جديد"), "Good": ("Good", "جيد"), "Fair": ("Fair", "مقبول"), "Damaged": ("Damaged", "تالف")}
RESULTS = {"Healthy": "Healthy / سليم", "Needs Attention": "Needs Attention / يحتاج إلى متابعة", "Faulty": "Faulty / معطّل", "Retired": "Retired / خارج الخدمة"}
KINDS = {"Inspection": "فحص دوري", "Maintenance": "صيانة", "Repair": "إصلاح", "Diagnostic": "فحص تشخيصي", "Upgrade": "ترقية", "Decommission": "إخراج من الخدمة"}


def _pair(table, key):
	en, ar = table.get(key, (key or "", ""))
	return "%s / %s" % (esc(en), esc(ar)) if ar else esc(en)


def _user_name(user):
	return (frappe.db.get_value("User", user, "full_name") or user) if user else ""


def _department(name):
	"""'الإدارة المالية / Finance Department' (the English name when the department has one)."""
	if not name:
		return "-"
	english = frappe.db.get_value("Help Desk Department", name, "name_en")
	return "%s / %s" % (esc(name), esc(english)) if english else esc(name)


def _row(en, ar, value):
	return '<tr><td class="k">%s<span class="bi">%s</span></td><td>%s</td></tr>' % (esc(en), esc(ar), value if value not in (None, "") else "-")


def logo_src(url):
	"""The logo as a data URI, so it prints (and goes into the PDF) without a second request; the URL itself if the file cannot be read."""
	if not url:
		return None
	try:
		if url.startswith("/assets/aqarat_it/"):
			path = frappe.get_app_path("aqarat_it", "public", url[len("/assets/aqarat_it/"):])
		elif url.startswith("/private/files/"):
			path = frappe.get_site_path("private", "files", os.path.basename(url))
		elif url.startswith("/files/"):
			path = frappe.get_site_path("public", "files", os.path.basename(url))
		else:
			return url
		if os.path.getsize(path) > 1_500_000:
			return url
		with open(path, "rb") as fh:
			return "data:%s;base64,%s" % (mimetypes.guess_type(path)[0] or "image/png", base64.b64encode(fh.read()).decode())
	except Exception:  # noqa: BLE001
		return url


def company_of(doc):
	"""The company record of a document: its own, else the company of its device."""
	name = doc.get("company")
	if not name:
		asset = doc.get("asset") or ((doc.get("assets") or [None])[0] or {}).get("asset")
		name = frappe.db.get_value("Device Asset", asset, "company") if asset else None
	return frappe.db.get_value("Help Desk Company", name, ["company_name", "name_en", "logo"], as_dict=True) if name else None


def _header(title_en, title_ar, doc, date):
	company = company_of(doc)
	if company:
		src = logo_src(company.logo)
		brand = '<div class="co">%s<div><b>%s</b><div class="sub">%s</div></div></div>' % (
			('<img src="%s" alt="">' % esc(src)) if src else "", esc(company.company_name), esc(company.name_en or ""))
	else:
		brand = '<div class="co"><div><b>Aqarat IT Help Desk</b><div class="sub">عقارات - الدعم الفني</div></div></div>'
	return (
		'<div class="hd">%s<div style="text-align:center"><h1>%s</h1><div class="sub">%s</div></div>'
		'<div style="text-align:end"><b>%s</b><div class="sub">%s</div></div></div>' % (brand, esc(title_en), esc(title_ar), esc(doc.name), esc(both_dates(date)))
	)


def _footer():
	return '<div class="stamp">Printed on / تاريخ الطباعة: %s</div>' % esc(both_dates(frappe.utils.nowdate()))


def handover_html(doc):
	"""The receipt of a device handover, with the table of its devices and the signature lines."""
	issue = doc.handover_type == "Issue"
	rows = []
	for i, r in enumerate(doc.assets or [], 1):
		tag = frappe.db.get_value("Device Asset", r.asset, "asset_tag") or r.asset
		note = (" — " + esc(r.notes)) if r.notes else ""
		rows.append("<tr><td>%d</td><td>%s</td><td>%s</td><td>%s</td><td>%s%s</td></tr>" % (i, esc(tag), esc(r.asset_name or r.asset), esc(r.serial_no or "-"), _pair(CONDITIONS, r.condition), note))
	info = "".join([
		_row("Handover type", "نوع العملية", _pair(TYPES, doc.handover_type)),
		_row("Employee", "الموظف", esc(doc.employee_name or doc.employee)),
		_row("Department", "الإدارة", _department(doc.department)),
		_row("Accessories", "الملحقات", esc(doc.accessories)),
		_row("Notes", "ملاحظات", esc(doc.notes)),
	])
	if issue:
		terms_en = "I confirm that I received the devices above in the condition stated, and I will use them only for work, keep them safe and return them on request or when I leave."
		terms_ar = "أقرّ باستلامي الأجهزة المذكورة أعلاه بالحالة الموضحة، وأتعهد باستخدامها في أعمال الشركة فقط والمحافظة عليها وإعادتها عند الطلب أو عند انتهاء عملي."
	else:
		terms_en = "IT confirms that the devices above were received back in the condition stated."
		terms_ar = "يؤكد قسم تقنية المعلومات استلام الأجهزة المذكورة أعلاه بالحالة الموضحة."
	signature = ""
	if doc.signature and str(doc.signature).startswith("data:image"):
		signature = '<img src="%s">' % esc(doc.signature)
	return (
		CSS + '<div class="aq">' + _header("Device handover receipt", "سند تسليم واستلام جهاز", doc, doc.handover_date)
		+ "<table>" + info + "</table>"
		+ '<table><tr><th style="width:5%">#</th><th>Asset tag<span class="bi">رقم الأصل</span></th><th>Device<span class="bi">الجهاز</span></th>'
		'<th>Serial number<span class="bi">الرقم التسلسلي</span></th><th>Condition<span class="bi">الحالة</span></th></tr>' + "".join(rows) + "</table>"
		+ '<div class="terms"><p>%s</p><p dir="rtl">%s</p></div>' % (esc(terms_en), esc(terms_ar))
		+ '<div class="sig"><div><span class="t">Handled by (IT) / مسؤول الدعم الفني</span><br>%s</div>'
		'<div><span class="t">Employee signature / توقيع الموظف</span>%s%s</div></div>' % (esc(_user_name(doc.delivered_by)), signature, esc(doc.employee_name or ""))
		+ _footer() + "</div>"
	)


def report_html(doc):
	"""The technical report of a device: condition snapshot, findings, parts and cost."""
	yes_no = "Yes / نعم" if doc.disk_encrypted else "No / لا"
	info = "".join([
		_row("Device", "الجهاز", esc("%s — %s" % (doc.asset_name or "", doc.asset))),
		_row("Report type / Result", "نوع التقرير / النتيجة", esc("%s / %s" % (doc.report_type, KINDS.get(doc.report_type, ""))) + " — " + esc(RESULTS.get(doc.result, doc.result))),
		_row("Technician", "الفني", esc(_user_name(doc.technician))),
		_row("Operating system", "نظام التشغيل", esc(doc.operating_system)),
		_row("Processor / Memory / Storage", "المعالج / الذاكرة / التخزين", esc("%s / %s GB / %s GB" % (doc.cpu or "-", doc.ram_gb or "-", doc.storage_gb or "-"))),
		_row("Disk / Battery health", "صحة القرص / البطارية", esc("%s%% / %s%%" % (doc.disk_health_pct or "-", doc.battery_health_pct or "-"))),
		_row("Antivirus / Encryption", "مضاد الفيروسات / التشفير", esc("%s / " % (doc.antivirus_status or "-")) + yes_no),
		_row("Findings", "الملاحظات الفنية", doc.findings),  # rich text of the Text Editor, already HTML
		_row("Actions taken", "الإجراءات المتخذة", doc.actions_taken),
		_row("Recommendations", "التوصيات", esc(doc.recommendations)),
	])
	parts = ""
	if doc.parts:
		body = "".join("<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>" % (esc(p.part_name), esc(p.quantity), esc(p.unit_cost), esc(p.amount)) for p in doc.parts)
		parts = ('<table><tr><th>Part / item<span class="bi">القطعة</span></th><th>Quantity<span class="bi">الكمية</span></th>'
			'<th>Unit cost<span class="bi">تكلفة الوحدة</span></th><th>Amount<span class="bi">المبلغ</span></th></tr>%s</table>' % body)
	return (
		CSS + '<div class="aq">' + _header("Device technical report", "تقرير تقني للجهاز", doc, doc.report_date)
		+ "<table>" + info + "</table>" + parts
		+ "<table>" + _row("Total cost", "التكلفة الإجمالية", esc(doc.total_cost)) + "</table>"
		+ '<div class="sig"><div><span class="t">Technician / الفني</span></div><div><span class="t">IT Manager / مدير تقنية المعلومات</span></div></div>'
		+ _footer() + "</div>"
	)


STATUSES = {"In Stock": "في المخزون", "Assigned": "مسلَّم", "In Repair": "قيد الصيانة", "Retired": "خارج الخدمة", "Lost": "مفقود"}
HEALTH = {"Good": "جيد", "Needs Attention": "يحتاج إلى متابعة", "Faulty": "معطّل"}


def _both(table, key):
	return "%s / %s" % (esc(key), esc(table[key])) if key in table else esc(key)


def asset_html(doc):
	"""The card of a device: identification, assignment, purchase and warranty, specifications, and its recent history."""
	info = "".join([
		_row("Asset tag", "رقم الأصل", "<b>%s</b>" % esc(doc.asset_tag)),
		_row("Device", "الجهاز", esc(doc.asset_name)),
		_row("Category", "الفئة", esc(doc.asset_category)),
		_row("Status / Health", "الحالة / الصحة الفنية", _both(STATUSES, doc.status or "") + (" — " + _both(HEALTH, doc.health) if doc.health else "")),
		_row("Brand / Model", "العلامة / الطراز", esc("%s / %s" % (doc.brand or "-", doc.model or "-"))),
		_row("Serial number / Hostname", "الرقم التسلسلي / اسم الجهاز", esc("%s / %s" % (doc.serial_no or "-", doc.hostname or "-"))),
		_row("Assigned to / Username", "المسلَّم إليه / اسم المستخدم", esc("%s / %s" % (doc.assigned_to_name or "-", doc.device_username or "-"))),
		_row("Department / Location", "الإدارة / الموقع", _department(doc.department) + " / " + esc(doc.location or "-")),
		_row("Purchase date / cost", "تاريخ الشراء / التكلفة", esc("%s / %s" % (doc.purchase_date or "-", doc.purchase_cost or "-"))),
		_row("Supplier", "المورّد", esc(doc.vendor or doc.supplier)),
		_row("Warranty expiry", "انتهاء الضمان", esc(both_dates(doc.warranty_expiry)) if doc.warranty_expiry else "-"),
		_row("Operating system", "نظام التشغيل", esc(doc.operating_system)),
		_row("Processor / Memory / Storage", "المعالج / الذاكرة / التخزين", esc("%s / %s GB / %s GB" % (doc.cpu or "-", doc.ram_gb or "-", doc.storage_gb or "-"))),
		_row("IP / MAC address", "عنوان IP / MAC", esc("%s / %s" % (doc.ip_address or "-", doc.mac_address or "-"))),
		_row("Last report / Next inspection", "آخر تقرير / الفحص القادم", esc("%s / %s" % (doc.last_report_date or "-", doc.next_inspection_date or "-"))),
		_row("Notes", "ملاحظات", esc(doc.notes)),
	])
	moves = frappe.db.sql(
		"""select h.name, h.handover_date, h.handover_type, h.employee_name from `tabAsset Handover` h join `tabHandover Asset` c on c.parent = h.name
		where c.asset = %s and h.docstatus = 1 order by h.handover_date desc, h.creation desc limit 8""", (doc.name,), as_dict=True)
	history = ""
	if moves:
		body = "".join("<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>" % (esc(m.name), esc(m.handover_date), _pair(TYPES, m.handover_type), esc(m.employee_name)) for m in moves)
		history = ('<table><tr><th>Handover<span class="bi">العملية</span></th><th>Date<span class="bi">التاريخ</span></th><th>Type<span class="bi">النوع</span></th>'
			'<th>Employee<span class="bi">الموظف</span></th></tr>%s</table>' % body)
	reports = frappe.get_all("Device Technical Report", filters={"asset": doc.name}, fields=["name", "report_date", "report_type", "result"], order_by="report_date desc", limit_page_length=5)
	report_rows = ""
	if reports:
		body = "".join("<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>" % (esc(r.name), esc(r.report_date), esc(r.report_type), esc(RESULTS.get(r.result, r.result))) for r in reports)
		report_rows = ('<table><tr><th>Report<span class="bi">التقرير</span></th><th>Date<span class="bi">التاريخ</span></th><th>Type<span class="bi">النوع</span></th>'
			'<th>Result<span class="bi">النتيجة</span></th></tr>%s</table>' % body)
	return (
		CSS + '<div class="aq">' + _header("Asset card", "بطاقة أصل", doc, doc.purchase_date or frappe.utils.nowdate())
		+ "<table>" + info + "</table>" + history + report_rows
		+ '<div class="sig"><div><span class="t">Prepared by (IT) / إعداد الدعم الفني</span></div><div><span class="t">Approved by / اعتماد</span></div></div>'
		+ _footer() + "</div>"
	)


BUILDERS = {"Asset Handover": handover_html, "Device Technical Report": report_html, "Device Asset": asset_html}


def html_of(doc):
	return BUILDERS[doc.doctype](doc)


def pdf_attachment(doc):
	"""[{fname, fcontent}] for frappe.sendmail, or None when the PDF cannot be made (the e-mail is still sent)."""
	try:
		from frappe.utils.pdf import get_pdf

		page = '<html dir="rtl"><head><meta charset="utf-8"></head><body>%s</body></html>' % html_of(doc)
		return [{"fname": "%s.pdf" % doc.name, "fcontent": get_pdf(page)}]
	except Exception:  # noqa: BLE001 - e.g. wkhtmltopdf missing
		frappe.log_error(frappe.get_traceback(), "Aqarat IT receipt PDF")
		return None


# Jinja methods for the Print Format records (Desk's Print button)
def handover_receipt(doc):
	return handover_html(doc)


def technical_report(doc):
	return report_html(doc)


def asset_card(doc):
	return asset_html(doc)
