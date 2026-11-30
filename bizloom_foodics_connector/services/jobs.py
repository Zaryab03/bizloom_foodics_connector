"""Background job entry points (run on the long queue)."""

import frappe

from bizloom_foodics_connector.services import branch_sync, product_sync, sales_sync

JOBS = {
	"Branches": branch_sync.sync_branches,
	"Products": product_sync.sync_products,
	"Sales": sales_sync.sync_sales,
}


def run_sync(sync_type: str, existing_log: str | None = None, **kwargs):
	try:
		JOBS[sync_type](existing_log=existing_log, **kwargs)
	except Exception:
		# SyncRun has already persisted the failure on the Sync Log.
		frappe.log_error(title=f"Foodics {sync_type} sync failed")
		frappe.db.commit()


def enqueue_sync(sync_type: str, existing_log: str | None = None, **kwargs):
	frappe.enqueue(
		"bizloom_foodics_connector.services.jobs.run_sync",
		queue="long",
		timeout=1800,
		sync_type=sync_type,
		existing_log=existing_log,
		**kwargs,
	)
