import frappe
from frappe.utils import flt


def reconcile_batch(batch_name: str) -> dict:
	"""Compare a batch's header totals with the sum of its summary lines."""
	batch = frappe.get_doc("Foodics Sales Batch", batch_name)
	rows = frappe.get_all(
		"Foodics Sales Summary",
		filters={"integration_batch": batch_name},
		fields=["sum(net_amount) as net", "sum(tax) as tax", "sum(total_amount) as total"],
	)[0]
	diff = {
		"net_sales": flt(batch.net_sales) - flt(rows.net),
		"vat": flt(batch.vat) - flt(rows.tax),
	}
	matched = all(abs(v) < 0.005 for v in diff.values())
	return {"matched": matched, "difference": diff}
