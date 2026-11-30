import frappe
from frappe import _
from frappe.model.document import Document

from bizloom_foodics_connector.services.inventory_sync import consumption_text


class FoodicsInventorySync(Document):
	def validate(self):
		branch = frappe.db.get_value("Foodics Branch Mapping", self.branch, ["erpnext_company", "erpnext_warehouse"], as_dict=True)
		if branch.erpnext_company != self.company:
			frappe.throw(_("Branch {0} belongs to company {1}.").format(self.branch, branch.erpnext_company))
		self.warehouse = self.warehouse or branch.erpnext_warehouse
		prod = frappe.db.get_value("Foodics Product Mapping", self.foodics_product, ["erpnext_item", "recipe_bom"], as_dict=True)
		self.erpnext_item, self.recipe_bom = prod.erpnext_item, prod.recipe_bom
		if self.recipe_bom and self.quantity_sold:
			self.calculated_ingredient_consumption = consumption_text(self.recipe_bom, self.quantity_sold)
		self.validate_duplicate()

	def validate_duplicate(self):
		dup = frappe.db.get_value(
			"Foodics Inventory Sync",
			{"sync_date": self.sync_date, "branch": self.branch, "foodics_product": self.foodics_product, "name": ("!=", self.name or "")},
			"name",
		)
		if dup:
			frappe.throw(_("An inventory sync for this branch, date and product already exists: {0}").format(dup), title=_("Duplicate Inventory Sync"))
