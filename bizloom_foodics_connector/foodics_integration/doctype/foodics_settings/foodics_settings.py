import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import get_datetime, now_datetime

from bizloom_foodics_connector.integrations.foodics.client import get_client
from bizloom_foodics_connector.integrations.foodics.exceptions import FoodicsError
from bizloom_foodics_connector.services import jobs
from bizloom_foodics_connector.services.base import SyncRun
from bizloom_foodics_connector.utils.security import require_integration_role, safe_error


class FoodicsSettings(Document):
	def validate(self):
		self.api_base_url = (self.api_base_url or "").strip()
		if self.api_base_url:
			if not self.api_base_url.startswith(("https://", "http://")):
				frappe.throw(_("API Base URL must start with https:// or http://"))
			if self.integration_mode == "Live" and not self.api_base_url.startswith("https://"):
				frappe.throw(_("Live mode requires an https:// API Base URL."))
		if self.enabled and self.integration_mode == "Live":
			if not self.api_base_url:
				frappe.throw(_("API Base URL is required to enable Live mode."))
			if not self.get_password("access_token", raise_exception=False):
				frappe.throw(_("Access Token is required to enable Live mode."))
		if self.token_expiry and self.enabled and get_datetime(self.token_expiry) <= now_datetime():
			frappe.msgprint(_("The Access Token has expired."), indicator="orange", alert=True)
		if self.automatic_sync_enabled and not self.enabled:
			frappe.throw(_("Enable the integration before enabling Automatic Sync."))

	# ---- whitelisted actions (server-side role checks; no secrets returned) ----
	@frappe.whitelist()
	def test_connection(self):
		require_integration_role()
		self.check_permission("read")
		try:
			with SyncRun("Connection Test", self) as run:
				client = get_client(self)
				run.secrets = client.auth.secrets
				client.test_connection()
			return {"ok": True, "message": _("Connection successful.")}
		except FoodicsError as exc:
			return {"ok": False, "message": safe_error(exc)}

	@frappe.whitelist()
	def fetch_branches(self):
		return self._queue("Branches")

	@frappe.whitelist()
	def fetch_products(self):
		return self._queue("Products")

	@frappe.whitelist()
	def sync_sales(self, from_date=None, to_date=None):
		return self._queue("Sales", from_date=from_date, to_date=to_date)

	def _queue(self, sync_type, **kwargs):
		require_integration_role()
		self.check_permission("read")
		if not self.enabled:
			frappe.throw(_("Enable Foodics Settings before running a sync."))
		jobs.enqueue_sync(sync_type, **kwargs)
		return {"queued": True, "message": _("{0} sync has been queued.").format(sync_type)}
