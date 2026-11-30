import frappe
from frappe import _
from frappe.model.document import Document

from bizloom_foodics_connector.utils.validation import check_account, require_when_enabled


class FoodicsPaymentMapping(Document):
	def validate(self):
		self.foodics_payment_method_id = (self.foodics_payment_method_id or "").strip()
		require_when_enabled(self, {"erpnext_account": "ERPNext Account"})
		if self.enabled and self.payment_type in ("Card", "Online") and not self.clearing_account:
			frappe.throw(
				_("Clearing Account is mandatory for {0} payments.").format(self.payment_type),
				title=_("Missing Mapping"),
			)
		check_account(self.erpnext_account, _("ERPNext Account"))
		check_account(self.clearing_account, _("Clearing Account"))
