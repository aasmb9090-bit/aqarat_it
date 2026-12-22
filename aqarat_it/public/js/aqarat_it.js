// Desk buttons for the main forms of Aqarat IT Help Desk.
frappe.ui.form.on("Device Asset", {
	refresh(frm) {
		if (frm.is_new()) return;
		if (frm.doc.status === "In Stock") {
			frm.add_custom_button(__("Issue to an employee"), () => frappe.new_doc("Asset Handover", { handover_type: "Issue", asset: frm.doc.name }), __("Create"));
		}
		if (frm.doc.status === "Assigned") {
			frm.add_custom_button(__("Receive back"), () => frappe.new_doc("Asset Handover", { handover_type: "Return", asset: frm.doc.name, employee: frm.doc.assigned_to }), __("Create"));
		}
		frm.add_custom_button(__("New technical report"), () => frappe.new_doc("Device Technical Report", { asset: frm.doc.name }), __("Create"));
		frm.add_custom_button(__("Open in the web app"), () => window.open("/it-helpdesk/assets/" + encodeURIComponent(frm.doc.name)));
	},
});

frappe.ui.form.on("Support Ticket", {
	refresh(frm) {
		if (frm.is_new()) return;
		if (!frm.doc.assigned_to && ["Open"].includes(frm.doc.status)) {
			frm.add_custom_button(__("Assign to me"), () => frm.set_value("assigned_to", frappe.session.user).then(() => frm.save()));
		}
		frm.add_custom_button(__("New technical report"), () => frappe.new_doc("Device Technical Report", { ticket: frm.doc.name, asset: frm.doc.asset }), __("Create"));
	},
});
