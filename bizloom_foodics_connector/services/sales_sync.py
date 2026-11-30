import frappe
from frappe.utils import flt, getdate

from bizloom_foodics_connector.integrations.foodics.client import get_client
from bizloom_foodics_connector.services import payment_mapping
from bizloom_foodics_connector.services.base import SyncRun


def import_batch(batch: dict, lines: list[dict]):
	"""Create a Sales Batch with its summary lines from canonical data.

	Duplicate batches (same branch/date/mode) and duplicate lines are rejected by the
	DocType validations. Every payment method used must have an enabled mapping.
	"""
	buckets = {"cash_sales": 0, "card_sales": 0, "online_sales": 0, "other_payments": 0}
	for line in lines:
		if line.get("payment_method"):
			buckets[payment_mapping.bucket_for(line["payment_method"])] += flt(line.get("total_amount"))

	doc = frappe.get_doc({"doctype": "Foodics Sales Batch", "status": "Imported", **batch, **buckets})
	doc.imported_at = frappe.utils.now_datetime()
	doc.insert()
	for line in lines:
		frappe.get_doc(
			{"doctype": "Foodics Sales Summary", **line, "integration_batch": doc.name}
		).insert()
	return doc


def sync_sales(from_date=None, to_date=None, existing_log=None):
	settings = frappe.get_cached_doc("Foodics Settings")
	with SyncRun("Sales", settings, existing_log=existing_log) as run:
		client = get_client(settings)
		run.secrets = client.auth.secrets
		lines = client.get_sales(getdate(from_date), getdate(to_date))
		# Batch assembly from verified canonical data is added with the live adapter.
		for _ in lines:
			run.count(True)
