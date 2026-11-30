import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt


class FoodicsSalesSummary(Document):
	def validate(self):
		if self.foodics_product:
			self.erpnext_item = frappe.db.get_value("Foodics Product Mapping", self.foodics_product, "erpnext_item")
		self.net_amount = flt(self.gross_amount) - flt(self.discount)
		self.total_amount = flt(self.net_amount) + flt(self.tax)
		self.validate_duplicate()

	def validate_duplicate(self):
		dup = frappe.db.get_value(
			"Foodics Sales Summary",
			{
				"foodics_transaction_id": self.foodics_transaction_id,
				"foodics_order_id": self.foodics_order_id or None,
				"foodics_product": self.foodics_product or None,
				"name": ("!=", self.name or ""),
			},
			"name",
		)
		if dup:
			frappe.throw(
				_("Transaction {0} for this order/product is already recorded in {1}.").format(self.foodics_transaction_id, dup),
				title=_("Duplicate Transaction"),
			)
