frappe.query_reports["Ticket Summary"] = {
	filters: [
		{"fieldname": "from_date", "label": __("From date"), "fieldtype": "Date", "default": frappe.datetime.month_start()},
		{"fieldname": "to_date", "label": __("To date"), "fieldtype": "Date", "default": frappe.datetime.get_today()},
		{"fieldname": "group_by", "label": __("Group by"), "fieldtype": "Select", "options": "Category\nStatus\nPriority\nAssigned to", "default": "Category"},
	],
};
