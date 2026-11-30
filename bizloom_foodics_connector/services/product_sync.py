import frappe

from bizloom_foodics_connector.integrations.foodics.client import get_client
from bizloom_foodics_connector.services.base import SyncRun


def apply_products(records: list[dict], run: SyncRun | None = None) -> None:
	"""Upsert product mappings. New products are created disabled until mapped to an Item."""
	for rec in records:
		try:
			pid = rec["foodics_product_id"]
			if frappe.db.exists("Foodics Product Mapping", pid):
				frappe.db.set_value(
					"Foodics Product Mapping",
					pid,
					{
						"foodics_product_name": rec["foodics_product_name"],
						"foodics_sku": rec.get("foodics_sku"),
					},
				)
			else:
				frappe.get_doc(
					{
						"doctype": "Foodics Product Mapping",
						"foodics_product_id": pid,
						"foodics_product_name": rec["foodics_product_name"],
						"foodics_sku": rec.get("foodics_sku"),
						"enabled": 0,
					}
				).insert(ignore_permissions=True)
			run and run.count(True)
		except Exception:
			frappe.log_error(title="Foodics product sync record failed")
			run and run.count(False)


def sync_products(existing_log=None):
	settings = frappe.get_cached_doc("Foodics Settings")
	with SyncRun("Products", settings, existing_log=existing_log) as run:
		client = get_client(settings)
		run.secrets = client.auth.secrets
		apply_products(client.get_products(), run)
