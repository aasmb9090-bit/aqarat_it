frappe.query_reports["Warranty Expiry"] = {
	filters: [
		{"fieldname": "within_days", "label": __("Expiring within (days)"), "fieldtype": "Int", "default": 90},
		{"fieldname": "asset_category", "label": __("Category"), "fieldtype": "Link", "options": "Device Category"},
	],
};
