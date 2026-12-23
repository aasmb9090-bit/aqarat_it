frappe.query_reports["Contract Register"] = {
	filters: [
		{"fieldname": "status", "label": __("Status"), "fieldtype": "Select", "options": "\nDraft\nActive\nExpiring Soon\nExpired\nTerminated\nRenewed"},
		{"fieldname": "vendor", "label": __("Vendor"), "fieldtype": "Link", "options": "Service Vendor"},
		{"fieldname": "contract_type", "label": __("Contract type"), "fieldtype": "Select", "options": "\nMaintenance and Support\nSoftware License\nSubscription\nWarranty Extension\nInternet and Telecom\nLease\nService Level Agreement\nOther"},
		{"fieldname": "ending_within_days", "label": __("Ending within (days)"), "fieldtype": "Int"},
	],
};
