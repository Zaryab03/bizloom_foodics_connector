import frappe

from bizloom_foodics_connector.integrations.foodics.client import get_client
from bizloom_foodics_connector.services.base import SyncRun


def apply_branches(records: list[dict], company: str, run: SyncRun | None = None) -> None:
	"""Upsert branch mappings. New branches are created disabled until mapped."""
	for rec in records:
		try:
			bid = rec["foodics_branch_id"]
			if frappe.db.exists("Foodics Branch Mapping", bid):
				frappe.db.set_value(
					"Foodics Branch Mapping", bid, "foodics_branch_name", rec["foodics_branch_name"]
				)
			else:
				frappe.get_doc(
					{
						"doctype": "Foodics Branch Mapping",
						"foodics_branch_id": bid,
						"foodics_branch_name": rec["foodics_branch_name"],
						"erpnext_company": company,
						"enabled": 0,
					}
				).insert(ignore_permissions=True)
			run and run.count(True)
		except Exception:
			frappe.log_error(title="Foodics branch sync record failed")
			run and run.count(False)


def sync_branches(existing_log=None):
	settings = frappe.get_cached_doc("Foodics Settings")
	with SyncRun("Branches", settings, existing_log=existing_log) as run:
		run.secrets = get_client(settings).auth.secrets
		apply_branches(get_client(settings).get_branches(), settings.company, run)
