frappe.query_reports["Device Technical Reports"] = {
	filters: [
		{"fieldname": "company", "label": __("Company"), "fieldtype": "Link", "options": "Help Desk Company"},
		{"fieldname": "from_date", "label": __("From date"), "fieldtype": "Date", "default": frappe.datetime.year_start()},
		{"fieldname": "to_date", "label": __("To date"), "fieldtype": "Date", "default": frappe.datetime.get_today()},
		{"fieldname": "report_type", "label": __("Report type"), "fieldtype": "Select", "options": "\nInspection\nMaintenance\nRepair\nDiagnostic\nUpgrade\nDecommission"},
		{"fieldname": "result", "label": __("Result"), "fieldtype": "Select", "options": "\nHealthy\nNeeds Attention\nFaulty\nRetired"},
		{"fieldname": "asset", "label": __("Asset"), "fieldtype": "Link", "options": "Device Asset"},
	],
};
