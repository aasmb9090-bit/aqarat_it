frappe.query_reports["Asset Handover Log"] = {
	filters: [
		{"fieldname": "company", "label": __("Company"), "fieldtype": "Link", "options": "Help Desk Company"},
		{"fieldname": "from_date", "label": __("From date"), "fieldtype": "Date", "default": frappe.datetime.month_start()},
		{"fieldname": "to_date", "label": __("To date"), "fieldtype": "Date", "default": frappe.datetime.get_today()},
		{"fieldname": "handover_type", "label": __("Handover type"), "fieldtype": "Select", "options": "\nIssue\nReturn"},
		{"fieldname": "employee", "label": __("Employee"), "fieldtype": "Link", "options": "User"},
	],
};
