frappe.query_reports["Maintenance Cost by Asset"] = {
	filters: [
		{"fieldname": "from_date", "label": __("From date"), "fieldtype": "Date", "default": frappe.datetime.year_start()},
		{"fieldname": "to_date", "label": __("To date"), "fieldtype": "Date", "default": frappe.datetime.get_today()},
		{"fieldname": "asset_category", "label": __("Category"), "fieldtype": "Link", "options": "Device Category"},
	],
};
