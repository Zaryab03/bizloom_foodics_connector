import frappe
from frappe import _
from frappe.model.document import Document

from bizloom_foodics_connector.utils.validation import check_account, require_when_enabled


class FoodicsTaxMapping(Document):
	def validate(self):
		self.foodics_tax_id = (self.foodics_tax_id or "").strip()
		if self.tax_rate is None or not (0 <= self.tax_rate <= 100):
			frappe.throw(_("Tax Rate must be between 0 and 100."))
		require_when_enabled(
			self,
			{"erpnext_sales_tax_template": "ERPNext Sales Tax Template", "vat_account": "VAT Account"},
		)
		check_account(self.vat_account, _("VAT Account"))
