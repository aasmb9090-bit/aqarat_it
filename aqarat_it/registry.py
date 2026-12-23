"""What the web app shows: documents, columns, forms, actions and the home screen. Pure data.

Strings are English source texts, translated in the UI through translations/ar.csv. A field name that a
site does not have is skipped at runtime, so a customised DocType degrades instead of failing.

Field tuples: (fieldname, label, fieldtype[, linked kind]). Filter values may use the tokens {today},
{today+N}, {today-N}, {month_start}, {user}.

Kind keys
---------
doctype, title, singular, icon, group      what and where it is listed
party, party_ar, date, amount, status       list columns (field names); party_ar is the title in Arabic
meta                                        extra fields shown under the title in lists
scopes / search                             filter chips and the fields searched
fields / tables / totals / computed / related   the detail page
base_filters                                always applied
staff_only                                  hidden from the employees who only use the help desk
form                                        create / edit form (sections, child tables, defaults, staff_only fields)
actions / shortcuts                         buttons on the detail page (see app_api/documents.py)
print_format                                the print format of the "Print" button
"""

GROUPS = [
	{"key": "support", "label": "Support", "icon": "headset"},
	{"key": "assets", "label": "Asset management", "icon": "laptop"},
	{"key": "procurement", "label": "Contracts and vendors", "icon": "file-signature"},
	{"key": "knowledge", "label": "Knowledge base", "icon": "book-open"},
	{"key": "master", "label": "Reference data", "icon": "layers"},
]

OPEN_TICKET = ["Open", "In Progress", "Waiting for User"]
STAFF_FIELDS = ["requester"]


def _scopes(*rows):
	return [{"key": k, "label": label, "filters": f} for k, label, f in rows] + [{"key": "all", "label": "All", "filters": []}]


KINDS = {
	# ───────────────────────── Support ─────────────────────────
	"tickets": {
		"doctype": "Support Ticket",
		"title": "Tickets",
		"singular": "Ticket",
		"icon": "ticket",
		"group": "support",
		"party": "subject",
		"date": "opened_on",
		"status": "status",
		"meta": ["requester_name", "category", "priority", "assigned_to"],
		"search": ["name", "subject", "requester_name", "category", "assigned_to", "asset"],
		"search_hint": "Search tickets, requesters, categories",
		"scopes": _scopes(
			("open", "Open", [["status", "in", OPEN_TICKET]]),
			("unassigned", "Unassigned", [["status", "in", OPEN_TICKET], ["assigned_to", "is", "not set"]]),
			("urgent", "High priority", [["status", "in", OPEN_TICKET], ["priority", "in", ["High", "Critical"]]]),
			("overdue", "Overdue", [["status", "in", OPEN_TICKET], ["due_by", "<", "{today}"]]),
			("mine", "My tickets", [["requester", "=", "{user}"]]),
			("assigned", "Assigned to me", [["assigned_to", "=", "{user}"], ["status", "in", OPEN_TICKET]]),
			("resolved", "Resolved", [["status", "in", ["Resolved", "Closed"]]]),
		),
		"fields": [
			("category", "Category", "Data"),
			("priority", "Priority", "Data"),
			("requester_name", "Requester", "Data"),
			("department", "Department", "Data"),
			("contact_phone", "Phone / extension", "Data"),
			("asset", "Related device", "Data", "assets"),
			("assigned_to", "Assigned to", "Data"),
			("opened_on", "Opened on", "Datetime"),
			("due_by", "Due by", "Datetime"),
			("resolved_on", "Resolved on", "Datetime"),
			("description", "Issue", "Text Editor"),
			("resolution", "Resolution", "Text Editor"),
		],
		"related": [
			{"title": "Technical reports", "kind": "tech-reports", "link_field": "ticket"},
		],
		"actions": [
			{"key": "take", "label": "Assign to me", "staff": True, "primary": True, "set": {"assigned_to": "{user}", "status": "In Progress"},
			 "when": {"status": ["Open", "In Progress", "Waiting for User"]}, "message": "Ticket assigned to you"},
			{"key": "wait", "label": "Waiting for the user", "staff": True, "set": {"status": "Waiting for User"},
			 "when": {"status": ["Open", "In Progress"]}, "message": "Ticket is waiting for the user"},
			{"key": "resolve", "label": "Resolve", "staff": True, "primary": True, "set": {"resolution": "{resolution}", "status": "Resolved"},
			 "params": [{"name": "resolution", "label": "Resolution", "type": "Small Text", "reqd": 1}],
			 "when": {"status": ["Open", "In Progress", "Waiting for User"]}, "message": "Ticket resolved"},
			{"key": "close", "label": "Close", "staff": True, "set": {"status": "Closed"}, "when": {"status": ["Resolved"]}, "message": "Ticket closed"},
			{"key": "reopen", "label": "Reopen", "staff": True, "set": {"status": "In Progress"}, "when": {"status": ["Resolved", "Closed"]}, "message": "Ticket reopened"},
		],
		"shortcuts": [
			{"label": "New technical report", "kind": "tech-reports", "prefill": {"ticket": "{name}", "asset": "{asset}"}, "when": {"status": OPEN_TICKET}},
		],
		"form": {
			"sections": [
				{"title": "Request", "fields": ["subject", "category", "priority", "asset"]},
				{"title": "Describe the issue", "fields": ["description", "department", "contact_phone"]},
				{"title": "Handling", "fields": ["requester", "status", "assigned_to", "due_by", "resolution"]},
			],
			"staff_only": STAFF_FIELDS,
			"defaults": {"priority": "Medium"},
		},
	},
	"hardware-requests": {
		"doctype": "Hardware Request",
		"title": "Hardware requests",
		"singular": "Hardware request",
		"icon": "laptop",
		"group": "support",
		"party": "item_description",
		"date": "needed_by",
		"status": "status",
		"meta": ["requester_name", "request_type", "asset_category"],
		"search": ["name", "item_description", "requester_name", "asset_category"],
		"search_hint": "Search hardware requests",
		"scopes": _scopes(
			("pending", "Pending", [["status", "=", "Pending"]]),
			("approved", "To fulfil", [["status", "=", "Approved"]]),
			("mine", "My requests", [["requester", "=", "{user}"]]),
			("done", "Fulfilled", [["status", "=", "Fulfilled"]]),
		),
		"fields": [
			("request_type", "Request type", "Data"),
			("asset_category", "Device category", "Data", "device-categories"),
			("quantity", "Quantity", "Int"),
			("requester_name", "Requester", "Data"),
			("department", "Department", "Data"),
			("needed_by", "Needed by", "Date"),
			("priority", "Priority", "Data"),
			("justification", "Why is it needed?", "Small Text"),
			("replaces_asset", "Device to replace", "Data", "assets"),
			("approver", "Decided by", "Data"),
			("decision_notes", "Decision notes", "Small Text"),
			("fulfilled_asset", "Device provided", "Data", "assets"),
		],
		"actions": [
			{"key": "approve", "label": "Approve", "staff": True, "primary": True, "set": {"status": "Approved"}, "when": {"status": ["Pending"]}, "message": "Request approved"},
			{"key": "reject", "label": "Reject", "staff": True, "tone": "danger", "set": {"status": "Rejected", "decision_notes": "{decision_notes}"},
			 "params": [{"name": "decision_notes", "label": "Reason", "type": "Small Text", "reqd": 1}], "when": {"status": ["Pending", "Approved"]}, "message": "Request rejected"},
			{"key": "fulfil", "label": "Mark as fulfilled", "staff": True, "primary": True, "set": {"status": "Fulfilled", "fulfilled_asset": "{asset}"},
			 "params": [{"name": "asset", "label": "Device provided", "type": "Link", "options": "Device Asset"}], "when": {"status": ["Approved"]}, "message": "Request fulfilled"},
			{"key": "cancel", "label": "Cancel request", "set": {"status": "Cancelled"}, "confirm": "Cancel this request?", "staff": True, "when": {"status": ["Pending"]}, "message": "Request cancelled"},
		],
		"shortcuts": [
			{"label": "Issue the device", "kind": "handovers", "prefill": {"handover_type": "Issue", "asset": "{fulfilled_asset}", "employee": "{requester}"}, "when": {"status": ["Approved", "Fulfilled"]}},
		],
		"form": {
			"sections": [
				{"title": "Request", "fields": ["request_type", "item_description", "asset_category", "quantity", "needed_by", "priority"]},
				{"title": "Justification", "fields": ["justification", "replaces_asset", "department"]},
				{"title": "Decision", "fields": ["requester", "status", "decision_notes", "fulfilled_asset"]},
			],
			"staff_only": STAFF_FIELDS,
			"defaults": {"request_type": "New", "quantity": 1, "priority": "Medium"},
		},
	},
	"access-requests": {
		"doctype": "Access Request",
		"title": "Access requests",
		"singular": "Access request",
		"icon": "lock",
		"group": "support",
		"party": "system_name",
		"date": "needed_until",
		"status": "status",
		"meta": ["requester_name", "access_type", "permission_level"],
		"search": ["name", "system_name", "requester_name", "permission_level"],
		"search_hint": "Search access requests",
		"scopes": _scopes(
			("pending", "Pending", [["status", "=", "Pending"]]),
			("approved", "To complete", [["status", "=", "Approved"]]),
			("mine", "My requests", [["requester", "=", "{user}"]]),
		),
		"fields": [
			("access_type", "Request", "Data"),
			("permission_level", "Role / permission level", "Data"),
			("requester_name", "Requester", "Data"),
			("department", "Department", "Data"),
			("needed_until", "Needed until", "Date"),
			("justification", "Why is it needed?", "Small Text"),
			("approver", "Decided by", "Data"),
			("decision_notes", "Decision notes", "Small Text"),
		],
		"actions": [
			{"key": "approve", "label": "Approve", "staff": True, "primary": True, "set": {"status": "Approved"}, "when": {"status": ["Pending"]}, "message": "Request approved"},
			{"key": "reject", "label": "Reject", "staff": True, "tone": "danger", "set": {"status": "Rejected", "decision_notes": "{decision_notes}"},
			 "params": [{"name": "decision_notes", "label": "Reason", "type": "Small Text", "reqd": 1}], "when": {"status": ["Pending", "Approved"]}, "message": "Request rejected"},
			{"key": "complete", "label": "Mark as completed", "staff": True, "primary": True, "set": {"status": "Completed"}, "when": {"status": ["Approved"]}, "message": "Request completed"},
		],
		"form": {
			"sections": [
				{"title": "Request", "fields": ["system_name", "access_type", "permission_level", "needed_until"]},
				{"title": "Justification", "fields": ["justification", "department"]},
				{"title": "Decision", "fields": ["requester", "status", "decision_notes"]},
			],
			"staff_only": STAFF_FIELDS,
			"defaults": {"access_type": "Grant"},
		},
	},
	# ───────────────────────── Asset management ─────────────────────────
	"assets": {
		"doctype": "Device Asset",
		"title": "Assets",
		"singular": "Asset",
		"icon": "laptop",
		"group": "assets",
		"party": "asset_name",
		"date": "warranty_expiry",
		"status": "status",
		"meta": ["asset_tag", "asset_category", "assigned_to_name", "device_username", "serial_no"],
		"search": ["name", "asset_tag", "asset_name", "serial_no", "assigned_to_name", "device_username", "brand", "model", "hostname", "ip_address", "mac_address"],
		"search_hint": "Search by tag, name, serial number, user, username, IP",
		"scopes": _scopes(
			("stock", "In stock", [["status", "=", "In Stock"]]),
			("assigned", "Assigned", [["status", "=", "Assigned"]]),
			("repair", "In repair", [["status", "=", "In Repair"]]),
			("attention", "Needs attention", [["health", "in", ["Needs Attention", "Faulty"]], ["status", "not in", ["Retired", "Lost"]]]),
			("warranty", "Warranty ending", [["warranty_status", "in", ["Expiring Soon", "Expired"]], ["status", "not in", ["Retired", "Lost"]]]),
			("inspection", "Inspection due", [["next_inspection_date", "<=", "{today+14}"], ["status", "not in", ["Retired", "Lost"]]]),
			("retired", "Retired", [["status", "in", ["Retired", "Lost"]]]),
		),
		"fields": [
			("asset_tag", "Asset tag", "Data"),
			("asset_category", "Category", "Data", "device-categories"),
			("health", "Health", "Data"),
			("warranty_status", "Warranty", "Data"),
			("assigned_to_name", "Assigned to", "Data"),
			("device_username", "Username", "Data"),
			("department", "Department", "Data"),
			("location", "Location", "Data"),
			("brand", "Brand", "Data"),
			("model", "Model", "Data"),
			("serial_no", "Serial number", "Data"),
			("hostname", "Hostname", "Data"),
			("purchase_date", "Purchase date", "Date"),
			("purchase_cost", "Purchase cost", "Currency"),
			("vendor", "Supplier", "Data", "vendors"),
			("warranty_expiry", "Warranty expiry", "Date"),
			("last_report_date", "Last technical report", "Date"),
			("next_inspection_date", "Next inspection", "Date"),
			("operating_system", "Operating system", "Data"),
			("cpu", "Processor", "Data"),
			("ram_gb", "Memory (GB)", "Int"),
			("storage_gb", "Storage (GB)", "Int"),
			("ip_address", "IP address", "Data"),
			("mac_address", "MAC address", "Data"),
			("notes", "Notes", "Small Text"),
		],
		"related": [
			{"title": "Handovers", "kind": "handovers", "link_field": "asset", "hide_empty": False},
			{"title": "Technical reports", "kind": "tech-reports", "link_field": "asset", "hide_empty": False},
			{"title": "Tickets", "kind": "tickets", "link_field": "asset"},
		],
		"shortcuts": [
			{"label": "Issue to an employee", "kind": "handovers", "prefill": {"handover_type": "Issue", "asset": "{name}"}, "when": {"status": ["In Stock"]}},
			{"label": "Receive back", "kind": "handovers", "prefill": {"handover_type": "Return", "asset": "{name}", "employee": "{assigned_to}"}, "when": {"status": ["Assigned"]}},
			{"label": "New technical report", "kind": "tech-reports", "prefill": {"asset": "{name}"}, "when": {"status": ["In Stock", "Assigned", "In Repair"]}},
		],
		"form": {
			"sections": [
				{"title": "General", "fields": ["asset_tag", "asset_name", "asset_category", "status", "health"]},
				{"title": "Identification", "fields": ["brand", "model", "serial_no", "hostname"]},
				{"title": "Location and user", "fields": ["department", "location", "device_username"]},
				{"title": "Purchase and warranty", "fields": ["purchase_date", "purchase_cost", "vendor", "warranty_expiry"]},
				{"title": "Technical specifications", "fields": ["operating_system", "cpu", "ram_gb", "storage_gb", "ip_address", "mac_address", "next_inspection_date"]},
				{"title": "Notes", "fields": ["notes"]},
			],
			"staff_only": [],
			"defaults": {"status": "In Stock"},
		},
	},
	"handovers": {
		"doctype": "Asset Handover",
		"title": "Device handovers",
		"singular": "Handover",
		"icon": "package-check",
		"group": "assets",
		"party": "asset_name",
		"date": "handover_date",
		"meta": ["handover_type", "employee_name", "condition", "asset"],
		"search": ["name", "asset", "asset_name", "employee", "employee_name"],
		"search_hint": "Search handovers by device or employee",
		"print_format": "Aqarat IT - Handover Receipt",
		"scopes": _scopes(
			("draft", "Awaiting submission", [["docstatus", "=", 0]]),
			("issued", "Issued", [["docstatus", "=", 1], ["handover_type", "=", "Issue"]]),
			("returned", "Returned", [["docstatus", "=", 1], ["handover_type", "=", "Return"]]),
			("month", "This month", [["handover_date", ">=", "{month_start}"], ["docstatus", "=", 1]]),
		),
		"fields": [
			("handover_type", "Handover type", "Data"),
			("asset", "Asset", "Data", "assets"),
			("employee_name", "Employee", "Data"),
			("department", "Department", "Data"),
			("handover_date", "Handover date", "Date"),
			("delivered_by", "Handled by (IT)", "Data"),
			("condition", "Condition", "Data"),
			("accessories", "Accessories", "Small Text"),
			("notes", "Notes", "Small Text"),
			("acknowledged", "Employee acknowledges receipt of the device in the condition above", "Check"),
		],
		"form": {
			"sections": [
				{"title": "Handover", "fields": ["handover_type", "asset", "handover_date", "delivered_by"]},
				{"title": "Employee", "fields": ["employee", "department"]},
				{"title": "Condition", "fields": ["condition", "accessories", "notes"]},
				{"title": "Acknowledgement", "fields": ["acknowledged"]},
			],
			"staff_only": [],
			"fill_from": {"asset": {"department": "department", "employee": "assigned_to"}},
			"defaults": {"handover_type": "Issue", "handover_date": "{today}", "delivered_by": "{user}", "condition": "Good"},
		},
	},
	"tech-reports": {
		"doctype": "Device Technical Report",
		"title": "Technical reports",
		"singular": "Technical report",
		"icon": "clipboard-check",
		"group": "assets",
		"party": "asset_name",
		"date": "report_date",
		"status": "result",
		"amount": "total_cost",
		"meta": ["asset", "report_type", "technician"],
		"search": ["name", "asset", "asset_name", "technician", "report_type", "findings"],
		"search_hint": "Search technical reports by device or technician",
		"print_format": "Aqarat IT - Technical Report",
		"scopes": _scopes(
			("attention", "Needs attention", [["result", "in", ["Needs Attention", "Faulty"]]]),
			("repairs", "Repairs", [["report_type", "in", ["Repair", "Maintenance"]]]),
			("inspections", "Inspections", [["report_type", "=", "Inspection"]]),
			("month", "This month", [["report_date", ">=", "{month_start}"]]),
		),
		"fields": [
			("asset", "Asset", "Data", "assets"),
			("report_type", "Report type", "Data"),
			("result", "Result", "Data"),
			("report_date", "Report date", "Date"),
			("technician", "Technician", "Data"),
			("ticket", "Related ticket", "Data", "tickets"),
			("next_inspection_date", "Next inspection", "Date"),
			("operating_system", "Operating system", "Data"),
			("cpu", "Processor", "Data"),
			("ram_gb", "Memory (GB)", "Int"),
			("storage_gb", "Storage (GB)", "Int"),
			("disk_health_pct", "Disk health", "Percent"),
			("battery_health_pct", "Battery health", "Percent"),
			("antivirus_status", "Antivirus", "Data"),
			("last_patch_date", "Last system update", "Date"),
			("disk_encrypted", "Disk encrypted", "Check"),
			("findings", "Findings", "Text Editor"),
			("actions_taken", "Actions taken", "Text Editor"),
			("recommendations", "Recommendations", "Small Text"),
			("downtime_hours", "Downtime (hours)", "Float"),
		],
		"tables": [
			{"field": "parts", "title": "Parts used", "columns": [("part_name", "Part / item", "Data"), ("quantity", "Quantity", "Float"), ("unit_cost", "Unit cost", "Currency"), ("amount", "Amount", "Currency")]},
		],
		"totals": [
			{"label": "Parts cost", "field": "parts_cost"},
			{"label": "Labour cost", "field": "labor_cost"},
			{"label": "Total cost", "field": "total_cost"},
		],
		"form": {
			"sections": [
				{"title": "Report", "fields": ["asset", "report_type", "result", "report_date", "technician", "ticket", "next_inspection_date"]},
				{"title": "Condition snapshot", "fields": ["operating_system", "cpu", "ram_gb", "storage_gb", "disk_health_pct", "battery_health_pct", "antivirus_status", "last_patch_date", "disk_encrypted"]},
				{"title": "Findings", "fields": ["findings", "actions_taken", "recommendations"]},
				{"title": "Cost", "fields": ["labor_cost", "downtime_hours"]},
			],
			"tables": [{"field": "parts", "title": "Parts used", "columns": ["part_name", "quantity", "unit_cost"]}],
			"staff_only": [],
			"fill_from": {"asset": {"operating_system": "operating_system", "cpu": "cpu", "ram_gb": "ram_gb", "storage_gb": "storage_gb"}},
			"defaults": {"report_type": "Inspection", "result": "Healthy", "report_date": "{today}", "technician": "{user}"},
		},
	},
	# ───────────────────────── Contracts and vendors ─────────────────────────
	"contracts": {
		"doctype": "Service Contract",
		"title": "Contract management",
		"singular": "Contract",
		"icon": "file-signature",
		"group": "procurement",
		"staff_only": True,
		"party": "contract_title",
		"date": "end_date",
		"status": "status",
		"amount": "contract_value",
		"meta": ["vendor", "contract_type", "contract_no"],
		"search": ["name", "contract_title", "contract_no", "vendor", "contract_type"],
		"search_hint": "Search contracts by title, number or vendor",
		"scopes": _scopes(
			("active", "Active", [["status", "in", ["Active", "Expiring Soon"]]]),
			("ending", "Ending soon", [["status", "=", "Expiring Soon"]]),
			("expired", "Expired", [["status", "=", "Expired"]]),
			("draft", "Draft", [["status", "=", "Draft"]]),
			("mine", "My contracts", [["contract_owner", "=", "{user}"]]),
		),
		"fields": [
			("vendor", "Vendor", "Data", "vendors"),
			("contract_type", "Contract type", "Data"),
			("contract_no", "Contract number", "Data"),
			("contract_owner", "Contract owner", "Data"),
			("start_date", "Start date", "Date"),
			("end_date", "End date", "Date"),
			("signed_date", "Signed on", "Date"),
			("auto_renew", "Renews automatically", "Check"),
			("renewal_notice_days", "Warn before the end (days)", "Int"),
			("billing_cycle", "Billing cycle", "Data"),
			("payment_terms", "Payment terms", "Data"),
			("renewed_from", "Renewal of", "Data", "contracts"),
			("scope", "Scope of service", "Text Editor"),
			("terms", "Key terms and penalties", "Small Text"),
		],
		"tables": [
			{"field": "assets", "title": "Devices covered", "columns": [("asset", "Asset", "Data"), ("asset_name", "Asset name", "Data"), ("serial_no", "Serial number", "Data")]},
		],
		"actions": [
			{"key": "activate", "label": "Activate", "staff": True, "primary": True, "set": {"status": "Active"}, "when": {"status": ["Draft"]}, "message": "Contract activated"},
			{"key": "terminate", "label": "Terminate", "staff": True, "tone": "danger", "set": {"status": "Terminated"}, "confirm": "Terminate this contract?",
			 "when": {"status": ["Active", "Expiring Soon", "Draft"]}, "message": "Contract terminated"},
		],
		"shortcuts": [
			{"label": "Renew", "kind": "contracts", "prefill": {"contract_title": "{contract_title}", "contract_type": "{contract_type}", "vendor": "{vendor}", "renewed_from": "{name}",
			 "contract_value": "{contract_value}", "billing_cycle": "{billing_cycle}", "payment_terms": "{payment_terms}"}, "when": {"status": ["Active", "Expiring Soon", "Expired"]}},
		],
		"form": {
			"sections": [
				{"title": "Contract", "fields": ["contract_title", "contract_type", "vendor", "contract_no", "contract_owner", "renewed_from"]},
				{"title": "Period", "fields": ["start_date", "end_date", "signed_date", "auto_renew", "renewal_notice_days"]},
				{"title": "Value", "fields": ["contract_value", "billing_cycle", "payment_terms"]},
				{"title": "Scope", "fields": ["scope", "terms"]},
			],
			"tables": [{"field": "assets", "title": "Devices covered", "columns": ["asset"]}],
			"staff_only": [],
			"fill_from": {},
			"defaults": {"contract_type": "Maintenance and Support", "contract_owner": "{user}", "renewal_notice_days": 60, "start_date": "{today}"},
		},
	},
	"vendors": {
		"doctype": "Service Vendor",
		"title": "Vendors",
		"singular": "Vendor",
		"icon": "building-2",
		"group": "procurement",
		"staff_only": True,
		"party": "vendor_name",
		"status": "status",
		"meta": ["vendor_type", "contact_person", "phone", "city"],
		"search": ["name", "vendor_name", "contact_person", "phone", "email", "tax_number"],
		"search_hint": "Search vendors by name, contact or phone",
		"scopes": _scopes(("active", "Active", [["status", "=", "Active"]]), ("inactive", "Inactive", [["status", "in", ["Inactive", "Blacklisted"]]])),
		"fields": [
			("vendor_type", "Vendor type", "Data"),
			("contact_person", "Contact person", "Data"),
			("phone", "Phone", "Data"),
			("email", "E-mail", "Data"),
			("website", "Website", "Data"),
			("city", "City", "Data"),
			("address", "Address", "Small Text"),
			("tax_number", "VAT number", "Data"),
			("commercial_registration", "Commercial registration", "Data"),
			("payment_terms", "Payment terms", "Data"),
			("notes", "Notes", "Small Text"),
		],
		"related": [
			{"title": "Contracts", "kind": "contracts", "link_field": "vendor", "hide_empty": False},
			{"title": "Assets", "kind": "assets", "link_field": "vendor"},
		],
		"form": {
			"sections": [
				{"title": "General", "fields": ["vendor_name", "vendor_type", "status"]},
				{"title": "Contact", "fields": ["contact_person", "phone", "email", "website", "city", "address"]},
				{"title": "Company details", "fields": ["tax_number", "commercial_registration", "payment_terms"]},
				{"title": "Notes", "fields": ["notes"]},
			],
			"readonly": ["vendor_name"],
			"staff_only": [],
			"defaults": {"vendor_type": "Hardware Supplier", "status": "Active"},
		},
	},
	# ───────────────────────── Knowledge base ─────────────────────────
	"faqs": {
		"doctype": "Help Desk Question",
		"title": "FAQ articles",
		"singular": "FAQ article",
		"icon": "help-circle",
		"group": "knowledge",
		"staff_only": True,
		"party": "question_en",
		"party_ar": "question_ar",
		"status_map": {"field": "is_published", "values": {1: "Published", 0: "Hidden"}},
		"meta": ["category"],
		"search": ["name", "question_en", "question_ar", "answer_en", "answer_ar"],
		"search_hint": "Search questions and answers",
		"scopes": _scopes(("published", "Published", [["is_published", "=", 1]]), ("hidden", "Hidden", [["is_published", "=", 0]])),
		"fields": [
			("category", "Category", "Data"),
			("question_ar", "Question (Arabic)", "Data"),
			("answer_en", "Answer (English)", "Text Editor"),
			("answer_ar", "Answer (Arabic)", "Text Editor"),
			("sort_order", "Order", "Int"),
		],
		"form": {
			"sections": [
				{"title": "Question", "fields": ["question_en", "question_ar", "category", "sort_order", "is_published"]},
				{"title": "Answer", "fields": ["answer_en", "answer_ar"]},
			],
			"staff_only": [],
			"defaults": {"is_published": 1},
		},
	},
	# ───────────────────────── Reference data ─────────────────────────
	"device-categories": {
		"doctype": "Device Category",
		"title": "Device categories",
		"singular": "Device category",
		"icon": "layers",
		"group": "master",
		"staff_only": True,
		"party": "category_name",
		"meta": ["tag_prefix", "useful_life_years", "inspection_interval_days"],
		"search": ["name", "category_name", "tag_prefix"],
		"search_hint": "Search device categories",
		"scopes": _scopes(),
		"fields": [("tag_prefix", "Asset tag prefix", "Data"), ("useful_life_years", "Useful life (years)", "Int"), ("inspection_interval_days", "Inspection interval (days)", "Int"), ("description", "Description", "Small Text")],
		"related": [{"title": "Assets", "kind": "assets", "link_field": "asset_category"}],
		"form": {
			"sections": [{"title": "General", "fields": ["category_name", "tag_prefix", "useful_life_years", "inspection_interval_days", "description"]}],
			"readonly": ["category_name"],
			"staff_only": [],
		},
	},
	"ticket-categories": {
		"doctype": "Ticket Category",
		"title": "Ticket categories",
		"singular": "Ticket category",
		"icon": "tag",
		"group": "master",
		"staff_only": True,
		"party": "category_name",
		"meta": ["sla_hours", "default_priority", "default_assignee"],
		"search": ["name", "category_name"],
		"search_hint": "Search ticket categories",
		"scopes": _scopes(),
		"fields": [("sla_hours", "Resolution target (hours)", "Int"), ("default_priority", "Default priority", "Data"), ("default_assignee", "Default assignee", "Data"), ("description", "Description", "Small Text")],
		"related": [{"title": "Tickets", "kind": "tickets", "link_field": "category"}],
		"form": {
			"sections": [{"title": "General", "fields": ["category_name", "sla_hours", "default_priority", "default_assignee", "description"]}],
			"readonly": ["category_name"],
			"staff_only": [],
			"defaults": {"sla_hours": 24, "default_priority": "Medium"},
		},
	},
}

# Home screen of IT staff.
DASHBOARD = {
	"tiles": [
		{"key": "open", "label": "Open tickets", "kind": "tickets", "scope": "open", "icon": "ticket"},
		{"key": "unassigned", "label": "Unassigned tickets", "kind": "tickets", "scope": "unassigned", "tone": "warning", "icon": "user-x"},
		{"key": "urgent", "label": "High priority tickets", "kind": "tickets", "scope": "urgent", "tone": "danger", "icon": "alert-triangle"},
		{"key": "overdue", "label": "Overdue tickets", "kind": "tickets", "scope": "overdue", "tone": "danger", "icon": "alarm-clock"},
		{"key": "hw", "label": "Hardware requests to review", "kind": "hardware-requests", "scope": "pending", "tone": "warning", "icon": "laptop"},
		{"key": "acr", "label": "Access requests to review", "kind": "access-requests", "scope": "pending", "tone": "warning", "icon": "lock"},
		{"key": "stock", "label": "Devices in stock", "kind": "assets", "scope": "stock", "icon": "package"},
		{"key": "assigned", "label": "Devices assigned", "kind": "assets", "scope": "assigned", "icon": "user-check"},
		{"key": "repair", "label": "Devices in repair", "kind": "assets", "scope": "repair", "tone": "warning", "icon": "wrench"},
		{"key": "attention", "label": "Devices needing attention", "kind": "assets", "scope": "attention", "tone": "danger", "icon": "alert-triangle"},
		{"key": "warranty", "label": "Warranties ending", "kind": "assets", "scope": "warranty", "tone": "warning", "icon": "calendar-clock"},
		{"key": "inspection", "label": "Inspections due in 14 days", "kind": "assets", "scope": "inspection", "icon": "clipboard-check"},
		{"key": "contracts", "label": "Active contracts", "kind": "contracts", "scope": "active", "icon": "file-signature"},
		{"key": "contracts-ending", "label": "Contracts ending soon", "kind": "contracts", "scope": "ending", "tone": "warning", "icon": "calendar-clock"},
	],
	"recent": [
		{"kind": "tickets", "title": "Tickets to handle", "filters": [["status", "in", OPEN_TICKET]], "order": "opened_on desc", "limit": 6},
		{"kind": "handovers", "title": "Latest handovers", "filters": [["docstatus", "=", 1]], "order": "handover_date desc", "limit": 5},
		{"kind": "tech-reports", "title": "Latest technical reports", "filters": [], "order": "report_date desc", "limit": 5},
		{"kind": "hardware-requests", "title": "Hardware requests to review", "filters": [["status", "=", "Pending"]], "limit": 5},
	],
}

# What an employee sees below the quick links on the home screen.
USER_DASHBOARD = {
	"tiles": [
		{"key": "my-open", "label": "My open tickets", "kind": "tickets", "scope": "open", "icon": "ticket"},
		{"key": "my-devices", "label": "My devices", "kind": "assets", "scope": "assigned", "icon": "laptop"},
		{"key": "my-hw", "label": "My pending requests", "kind": "hardware-requests", "scope": "pending", "icon": "clock"},
	],
	"recent": [
		{"kind": "tickets", "title": "My latest tickets", "filters": [], "order": "modified desc", "limit": 5},
	],
}

# Filters offered when a report is opened (Script Reports keep theirs in a .js file, not in the database).
REPORT_FILTERS = {
	"Asset Inventory": [
		{"fieldname": "asset_category", "label": "Category", "fieldtype": "Link", "options": "Device Category"},
		{"fieldname": "status", "label": "Status", "fieldtype": "Select", "options": "\nIn Stock\nAssigned\nIn Repair\nRetired\nLost"},
		{"fieldname": "department", "label": "Department", "fieldtype": "Data"},
		{"fieldname": "assigned_to", "label": "Assigned to", "fieldtype": "Link", "options": "User"},
	],
	"Contract Register": [
		{"fieldname": "status", "label": "Status", "fieldtype": "Select", "options": "\nDraft\nActive\nExpiring Soon\nExpired\nTerminated\nRenewed"},
		{"fieldname": "vendor", "label": "Vendor", "fieldtype": "Link", "options": "Service Vendor"},
		{"fieldname": "contract_type", "label": "Contract type", "fieldtype": "Select", "options": "\nMaintenance and Support\nSoftware License\nSubscription\nWarranty Extension\nInternet and Telecom\nLease\nService Level Agreement\nOther"},
		{"fieldname": "ending_within_days", "label": "Ending within (days)", "fieldtype": "Int"},
	],
	"Vendor Summary": [
		{"fieldname": "vendor_type", "label": "Vendor type", "fieldtype": "Select", "options": "\nHardware Supplier\nSoftware and Licensing\nNetwork and Telecom\nMaintenance and Support\nCloud and Hosting\nOther"},
	],
	"Warranty Expiry": [
		{"fieldname": "within_days", "label": "Expiring within (days)", "fieldtype": "Int", "default": 90},
		{"fieldname": "asset_category", "label": "Category", "fieldtype": "Link", "options": "Device Category"},
	],
	"Asset Handover Log": [
		{"fieldname": "from_date", "label": "From date", "fieldtype": "Date", "default": "{month_start}"},
		{"fieldname": "to_date", "label": "To date", "fieldtype": "Date", "default": "{today}"},
		{"fieldname": "handover_type", "label": "Handover type", "fieldtype": "Select", "options": "\nIssue\nReturn"},
		{"fieldname": "employee", "label": "Employee", "fieldtype": "Link", "options": "User"},
	],
	"Device Technical Reports": [
		{"fieldname": "from_date", "label": "From date", "fieldtype": "Date", "default": "{year_start}"},
		{"fieldname": "to_date", "label": "To date", "fieldtype": "Date", "default": "{today}"},
		{"fieldname": "report_type", "label": "Report type", "fieldtype": "Select", "options": "\nInspection\nMaintenance\nRepair\nDiagnostic\nUpgrade\nDecommission"},
		{"fieldname": "result", "label": "Result", "fieldtype": "Select", "options": "\nHealthy\nNeeds Attention\nFaulty\nRetired"},
		{"fieldname": "asset", "label": "Asset", "fieldtype": "Link", "options": "Device Asset"},
	],
	"Maintenance Cost by Asset": [
		{"fieldname": "from_date", "label": "From date", "fieldtype": "Date", "default": "{year_start}"},
		{"fieldname": "to_date", "label": "To date", "fieldtype": "Date", "default": "{today}"},
		{"fieldname": "asset_category", "label": "Category", "fieldtype": "Link", "options": "Device Category"},
	],
	"Ticket Summary": [
		{"fieldname": "from_date", "label": "From date", "fieldtype": "Date", "default": "{month_start}"},
		{"fieldname": "to_date", "label": "To date", "fieldtype": "Date", "default": "{today}"},
		{"fieldname": "group_by", "label": "Group by", "fieldtype": "Select", "options": "Category\nStatus\nPriority\nAssigned to", "default": "Category"},
	],
}

LOOKUPS = {
	"Currency": {"filters": [["enabled", "=", 1]], "allowed": {}},
	"User": {"filters": [["enabled", "=", 1], ["user_type", "=", "System User"]], "allowed": {}},
}

NAV_EXTRA = []
