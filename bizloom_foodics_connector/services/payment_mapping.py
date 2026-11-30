import frappe

BUCKET_BY_TYPE = {
	"Cash": "cash_sales",
	"Card": "card_sales",
	"Online": "online_sales",
	"Other": "other_payments",
}


def resolve(payment_method_id: str):
	"""Return the enabled Payment Mapping for a Foodics payment method or throw."""
	doc = frappe.db.get_value(
		"Foodics Payment Mapping", payment_method_id, ["name", "enabled", "payment_type"], as_dict=True
	)
	if not doc or not doc.enabled:
		frappe.throw(
			f"No enabled Foodics Payment Mapping for payment method {payment_method_id}.",
			title="Missing Payment Mapping",
		)
	return doc


def bucket_for(payment_method_id: str) -> str:
	return BUCKET_BY_TYPE[resolve(payment_method_id).payment_type]
