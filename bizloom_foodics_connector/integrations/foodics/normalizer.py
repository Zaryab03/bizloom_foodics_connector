"""Canonical record shapes used between the integration and business layers.

Adapters translate raw Foodics payloads into these canonical dicts, so the
services never depend on raw API field names.
"""

from bizloom_foodics_connector.integrations.foodics.exceptions import FoodicsResponseError

CANONICAL_FIELDS = {
	"branch": ("foodics_branch_id", "foodics_branch_name"),
	"product": ("foodics_product_id", "foodics_product_name"),
	"payment_method": ("foodics_payment_method_id", "foodics_payment_method_name"),
	"tax": ("foodics_tax_id", "foodics_tax_name", "tax_rate"),
	"sales_line": ("foodics_transaction_id", "business_date"),
}


def validate_record(kind: str, record: dict) -> dict:
	"""Ensure a canonical record carries its required keys with usable values."""
	if not isinstance(record, dict):
		raise FoodicsResponseError(f"Expected a dict for {kind}, got {type(record).__name__}.")
	missing = [k for k in CANONICAL_FIELDS[kind] if record.get(k) in (None, "")]
	if missing:
		raise FoodicsResponseError(f"{kind} record is missing: {', '.join(missing)}")
	return record


def normalize_many(kind: str, records) -> list[dict]:
	return [validate_record(kind, r) for r in records]
