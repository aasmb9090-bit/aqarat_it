import frappe
from frappe import _
from frappe.model.document import Document


class SupportTicket(Document):
	def validate(self):
		from aqarat_it.workflow import enforce

		enforce(self)
		if self.is_new():
			self.apply_category_defaults()
			if not self.department:
				from aqarat_it.directory import employee_department

				self.department = employee_department(self.requester)
		if self.status in ("Resolved", "Closed"):
			if not self.resolution:
				frappe.throw(_("Please describe the resolution before resolving or closing the ticket."))
			if not self.resolved_on:
				self.resolved_on = frappe.utils.now_datetime()
		elif self.resolved_on:
			self.resolved_on = None
		if self.assigned_to and self.status == "Open":
			self.status = "In Progress"

	def apply_category_defaults(self):
		if not self.category:
			return
		cat = frappe.db.get_value("Ticket Category", self.category, ["sla_hours", "default_priority", "default_assignee"], as_dict=True)
		if not cat:
			return
		if cat.sla_hours and not self.due_by:
			self.due_by = frappe.utils.add_to_date(frappe.utils.now_datetime(), hours=cat.sla_hours)
		if cat.default_assignee and not self.assigned_to:
			self.assigned_to = cat.default_assignee

	def after_insert(self):
		from aqarat_it.notify import ticket_created

		ticket_created(self)

	def on_update(self):
		before = self.get_doc_before_save()
		if before and before.status != self.status:
			from aqarat_it.notify import ticket_status_changed

			ticket_status_changed(self)
		if before and before.assigned_to != self.assigned_to and self.assigned_to:
			from aqarat_it.notify import ticket_assigned

			ticket_assigned(self)
