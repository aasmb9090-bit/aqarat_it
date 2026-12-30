frappe.query_reports["Asset Inventory"] = {
	filters: [
		{"fieldname": "company", "label": __("Company"), "fieldtype": "Link", "options": "Help Desk Company"},
		{"fieldname": "asset_category", "label": __("Category"), "fieldtype": "Link", "options": "Device Category"},
		{"fieldname": "status", "label": __("Status"), "fieldtype": "Select", "options": "\nIn Stock\nAssigned\nIn Repair\nRetired\nLost"},
		{"fieldname": "department", "label": __("Department"), "fieldtype": "Data"},
		{"fieldname": "assigned_to", "label": __("Assigned to"), "fieldtype": "Link", "options": "User"},
	],
};
