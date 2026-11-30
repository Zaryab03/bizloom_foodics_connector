import frappe
from frappe import _
from frappe.model.document import Document
from frappe.model.naming import make_autoname
from frappe.utils import flt


class FoodicsSalesBatch(Document):
	def autoname(self):
		self.name = make_autoname("FSB-.YY.MM.-.#####", self.doctype)
		self.batch_id = self.name

	def validate(self):
		self.validate_branch()
		self.validate_amounts()
		self.validate_duplicate()

	def validate_branch(self):
		branch = frappe.db.get_value(
			"Foodics Branch Mapping", self.branch, ["enabled", "erpnext_company"], as_dict=True
		)
		if not branch or not branch.enabled:
			frappe.throw(_("Branch {0} is not an enabled Foodics Branch Mapping.").format(self.branch))
		if branch.erpnext_company != self.company:
			frappe.throw(_("Branch {0} is mapped to company {1}, not {2}.").format(self.branch, branch.erpnext_company, self.company))

	def validate_amounts(self):
		for f in ("gross_sales", "discounts", "vat", "refunds", "cash_sales", "card_sales", "online_sales", "other_payments", "number_of_orders"):
			if flt(self.get(f)) < 0:
				frappe.throw(_("{0} cannot be negative.").format(_(self.meta.get_label(f))))
		self.net_sales = flt(self.gross_sales) - flt(self.discounts)
		self.total_sales = flt(self.net_sales) + flt(self.vat) - flt(self.refunds)

	def validate_duplicate(self):
		"""Duplicate prevention: one live batch per branch/date/mode, one batch per reference."""
		if self.status == "Cancelled":
			return
		base = {"name": ("!=", self.name or ""), "status": ("!=", "Cancelled"), "integration_mode": self.integration_mode}
		dup = frappe.db.get_value("Foodics Sales Batch", {**base, "branch": self.branch, "business_date": self.business_date}, "name")
		if dup:
			frappe.throw(_("A batch for branch {0} on {1} already exists: {2}").format(self.branch, self.business_date, dup), title=_("Duplicate Batch"))
		if self.foodics_reference:
			dup = frappe.db.get_value("Foodics Sales Batch", {**base, "company": self.company, "foodics_reference": self.foodics_reference}, "name")
			if dup:
				frappe.throw(_("Foodics Reference {0} is already imported in {1}.").format(self.foodics_reference, dup), title=_("Duplicate Reference"))
