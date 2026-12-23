frappe.query_reports["Vendor Summary"] = {
	filters: [
		{"fieldname": "vendor_type", "label": __("Vendor type"), "fieldtype": "Select", "options": "\nHardware Supplier\nSoftware and Licensing\nNetwork and Telecom\nMaintenance and Support\nCloud and Hosting\nOther"},
	],
};
