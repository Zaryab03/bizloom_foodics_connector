import frappe
from frappe import _
from frappe.model.document import Document

from bizloom_foodics_connector.utils.validation import require_when_enabled


class FoodicsBranchMapping(Document):
	def validate(self):
		self.foodics_branch_id = (self.foodics_branch_id or "").strip()
		require_when_enabled(
			self,
			{
				"erpnext_company": "ERPNext Company",
				"erpnext_warehouse": "ERPNext Warehouse",
				"erpnext_cost_center": "ERPNext Cost Center",
			},
		)
		self.validate_company_links()

	def validate_company_links(self):
		if self.erpnext_warehouse:
			wh = frappe.db.get_value("Warehouse", self.erpnext_warehouse, ["company", "is_group", "disabled"], as_dict=True)
			if wh.company != self.erpnext_company:
				frappe.throw(_("Warehouse {0} belongs to company {1}.").format(self.erpnext_warehouse, wh.company))
			if wh.is_group:
				frappe.throw(_("Warehouse {0} is a group warehouse.").format(self.erpnext_warehouse))
			if wh.disabled:
				frappe.throw(_("Warehouse {0} is disabled.").format(self.erpnext_warehouse))
		if self.erpnext_cost_center:
			cc = frappe.db.get_value("Cost Center", self.erpnext_cost_center, ["company", "is_group", "disabled"], as_dict=True)
			if cc.company != self.erpnext_company:
				frappe.throw(_("Cost Center {0} belongs to company {1}.").format(self.erpnext_cost_center, cc.company))
			if cc.is_group:
				frappe.throw(_("Cost Center {0} is a group cost center.").format(self.erpnext_cost_center))
			if cc.disabled:
				frappe.throw(_("Cost Center {0} is disabled.").format(self.erpnext_cost_center))
