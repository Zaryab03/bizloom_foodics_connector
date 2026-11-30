import json

import frappe
from frappe.utils import flt


def calculate_consumption(recipe_bom: str, quantity_sold: float) -> list[dict]:
	"""Scale a BOM's ingredients by the quantity sold. Pure calculation; posts nothing."""
	bom = frappe.get_cached_doc("BOM", recipe_bom)
	factor = flt(quantity_sold) / (flt(bom.quantity) or 1)
	return [
		{"item_code": row.item_code, "uom": row.uom, "qty": flt(row.qty * factor, 6)} for row in bom.items
	]


def consumption_text(recipe_bom: str, quantity_sold: float) -> str:
	return json.dumps(calculate_consumption(recipe_bom, quantity_sold), indent=1)
