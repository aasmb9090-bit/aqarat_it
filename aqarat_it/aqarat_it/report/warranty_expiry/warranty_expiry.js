frappe.query_reports["Warranty Expiry"] = {
	filters: [
		{"fieldname": "within_days", "label": __("Expiring within (days)"), "fieldtype": "Int", "default": 90},
		{"fieldname": "company", "label": __("Company"), "fieldtype": "Link", "options": "Help Desk Company"},
		{"fieldname": "asset_category", "label": __("Category"), "fieldtype": "Link", "options": "Device Category"},
	],
};
