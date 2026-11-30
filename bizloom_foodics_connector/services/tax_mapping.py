import frappe


def resolve(tax_id: str):
	"""Return the enabled Tax Mapping for a Foodics tax or throw."""
	doc = frappe.db.get_value(
		"Foodics Tax Mapping", tax_id, ["name", "enabled", "tax_rate", "vat_account"], as_dict=True
	)
	if not doc or not doc.enabled:
		frappe.throw(f"No enabled Foodics Tax Mapping for tax {tax_id}.", title="Missing Tax Mapping")
	return doc
