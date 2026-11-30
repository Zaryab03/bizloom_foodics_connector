import frappe

from bizloom_foodics_connector.integrations import foodics


def run_scheduled_sync():
	"""Hourly entry point. Safe no-op until the integration is enabled and verified."""
	if not frappe.db.get_single_value("Foodics Settings", "enabled"):
		return
	if not frappe.db.get_single_value("Foodics Settings", "automatic_sync_enabled"):
		return
	if not foodics.LIVE_API_VERIFIED:
		return
	from bizloom_foodics_connector.services.jobs import enqueue_sync

	enqueue_sync("Sales")
