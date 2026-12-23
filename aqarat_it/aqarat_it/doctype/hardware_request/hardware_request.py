import frappe
from frappe import _
from frappe.model.document import Document


class HardwareRequest(Document):
	def validate(self):
		from aqarat_it.workflow import enforce

		enforce(self)
		if (self.quantity or 0) < 1:
			frappe.throw(_("Quantity must be at least 1."))
		if self.is_new() and not self.department:
			from aqarat_it.directory import employee_department

			self.department = employee_department(self.requester)
		before = self.get_doc_before_save()
		if before and before.status != self.status and self.status in ("Approved", "Rejected", "Fulfilled") and not self.approver:
			self.approver = frappe.session.user

	def after_insert(self):
		from aqarat_it.notify import request_created

		request_created(self, _("Hardware request"))

	def on_update(self):
		before = self.get_doc_before_save()
		if before and before.status != self.status:
			from aqarat_it.notify import request_decided

			request_decided(self, _("Hardware request"))
