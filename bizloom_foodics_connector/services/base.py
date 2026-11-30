"""Shared service plumbing: sync-log lifecycle."""

import logging

import frappe
from frappe.utils import now_datetime

from bizloom_foodics_connector.utils.security import safe_error

logger = logging.getLogger("bizloom_foodics_connector")


class SyncRun:
	"""Context manager that records a Foodics Sync Log for one operation.

	Does not commit; callers (background jobs) own the transaction.
	"""

	def __init__(self, sync_type, settings=None, branch=None, existing_log=None):
		self.settings = settings or frappe.get_cached_doc("Foodics Settings")
		self.sync_type = sync_type
		self.branch = branch
		self.existing_log = existing_log
		self.log = None
		self.secrets = []

	def __enter__(self):
		if self.existing_log:
			self.log = frappe.get_doc("Foodics Sync Log", self.existing_log)
			self.log.retry_count = (self.log.retry_count or 0) + 1
		else:
			self.log = frappe.new_doc("Foodics Sync Log")
			self.log.sync_type = self.sync_type
			self.log.company = self.settings.company
			self.log.branch = self.branch
			self.log.integration_mode = self.settings.integration_mode
		self.log.status = "Running"
		self.log.start_time = now_datetime()
		self.log.error_message = None
		self.log.records_processed = self.log.records_successful = self.log.records_failed = 0
		self.log.flags.ignore_permissions = True
		self.log.save() if self.log.name else self.log.insert()
		self._commit()  # keep the log even if the run later rolls back
		return self

	def count(self, ok: bool):
		self.log.records_processed += 1
		if ok:
			self.log.records_successful += 1
		else:
			self.log.records_failed += 1

	@staticmethod
	def _commit():
		if not frappe.flags.in_test:
			frappe.db.commit()

	def __exit__(self, exc_type, exc, tb):
		if exc and not frappe.flags.in_test:
			frappe.db.rollback()
			self.log.reload()
		self.log.end_time = now_datetime()
		if exc:
			self.log.status = "Failed"
			self.log.error_message = safe_error(exc, self.secrets)
			logger.error("Foodics %s sync failed: %s", self.sync_type, self.log.error_message)
		elif self.log.records_failed and self.log.records_successful:
			self.log.status = "Partial Success"
		elif self.log.records_failed:
			self.log.status = "Failed"
		else:
			self.log.status = "Success"
		self.log.flags.ignore_permissions = True
		self.log.save()
		self._update_settings()
		self._commit()
		return False  # never swallow exceptions

	def _update_settings(self):
		frappe.db.set_single_value("Foodics Settings", "last_sync_status", self.log.status)
		if self.log.status in ("Success", "Partial Success"):
			frappe.db.set_single_value("Foodics Settings", "last_successful_sync", self.log.end_time)
		frappe.clear_document_cache("Foodics Settings", "Foodics Settings")
