import frappe
from frappe import _
from frappe.model.document import Document

from bizloom_foodics_connector.utils.validation import require_when_enabled


class FoodicsProductMapping(Document):
	def validate(self):
		self.foodics_product_id = (self.foodics_product_id or "").strip()
		require_when_enabled(self, {"erpnext_item": "ERPNext Item"})
		self.validate_unique_sku()
		if self.erpnext_item:
			self.validate_item()
		if self.recipe_bom:
			self.validate_bom()

	def validate_unique_sku(self):
		if not self.foodics_sku:
			return
		other = frappe.db.get_value(
			"Foodics Product Mapping",
			{"foodics_sku": self.foodics_sku, "name": ("!=", self.name)},
			"name",
		)
		if other:
			frappe.throw(_("Foodics SKU {0} is already mapped on product {1}.").format(self.foodics_sku, other))

	def validate_item(self):
		item = frappe.db.get_value("Item", self.erpnext_item, ["disabled", "item_group", "stock_uom"], as_dict=True)
		if not item:
			frappe.throw(_("Item {0} does not exist.").format(self.erpnext_item))
		if item.disabled:
			frappe.throw(_("Item {0} is disabled.").format(self.erpnext_item))
		self.item_group = self.item_group or item.item_group
		self.uom = self.uom or item.stock_uom

	def validate_bom(self):
		bom = frappe.db.get_value("BOM", self.recipe_bom, ["item", "is_active", "docstatus"], as_dict=True)
		if not bom:
			frappe.throw(_("Recipe BOM {0} does not exist.").format(self.recipe_bom))
		if not self.erpnext_item:
			frappe.throw(_("Select an ERPNext Item before setting a Recipe BOM."))
		if bom.item != self.erpnext_item:
			frappe.throw(_("Recipe BOM {0} is for item {1}, not {2}.").format(self.recipe_bom, bom.item, self.erpnext_item))
		if bom.docstatus != 1 or not bom.is_active:
			frappe.throw(_("Recipe BOM {0} must be submitted and active.").format(self.recipe_bom))
