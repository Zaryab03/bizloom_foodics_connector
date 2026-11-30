"""Foodics client: the single entry point the business layer uses."""

import frappe

from bizloom_foodics_connector.integrations.foodics.adapter import BaseAdapter, PendingAdapter
from bizloom_foodics_connector.integrations.foodics.auth import AuthHandler
from bizloom_foodics_connector.integrations.foodics.normalizer import normalize_many
from bizloom_foodics_connector.integrations.foodics.pagination import paginate
from bizloom_foodics_connector.integrations.foodics.request import RequestHandler


class FoodicsClient:
	def __init__(self, settings, adapter: BaseAdapter | None = None):
		self.settings = settings
		self.adapter = adapter or PendingAdapter()
		self.auth = AuthHandler(settings)
		self.requests = RequestHandler(settings.api_base_url, secrets=self.auth.secrets)

	# -- used by adapters -------------------------------------------------
	def call(self, method: str, path: str, params=None, json=None) -> dict:
		headers = self.adapter.build_headers(self.auth.get_access_token())
		return self.requests.request(method, path, headers=headers, params=params, json=json)

	def paginate(self, fetch_page):
		return paginate(fetch_page)

	# -- operations used by services ------------------------------------
	def test_connection(self) -> dict:
		return self.adapter.test_connection(self)

	def get_branches(self) -> list[dict]:
		return normalize_many("branch", self.adapter.list_branches(self))

	def get_products(self) -> list[dict]:
		return normalize_many("product", self.adapter.list_products(self))

	def get_payment_methods(self) -> list[dict]:
		return normalize_many("payment_method", self.adapter.list_payment_methods(self))

	def get_taxes(self) -> list[dict]:
		return normalize_many("tax", self.adapter.list_taxes(self))

	def get_sales(self, from_date, to_date, branch_id=None) -> list[dict]:
		return normalize_many("sales_line", self.adapter.list_sales(self, from_date, to_date, branch_id))


def get_client(settings=None) -> FoodicsClient:
	settings = settings or frappe.get_cached_doc("Foodics Settings")
	return FoodicsClient(settings)
