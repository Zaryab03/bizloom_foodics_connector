"""Adapter contract between the generic client and a concrete Foodics API.

``PendingAdapter`` is the only adapter shipped. Endpoints, headers and payload
mapping must NOT be invented: a verified adapter will subclass ``BaseAdapter``
once the official Foodics documentation has been reviewed.
"""

from bizloom_foodics_connector.integrations.foodics.exceptions import FoodicsNotReadyError


class BaseAdapter:
	def build_headers(self, access_token: str) -> dict:
		raise NotImplementedError

	def test_connection(self, client) -> dict:
		raise NotImplementedError

	def list_branches(self, client):
		"""Return an iterable of canonical branch dicts."""
		raise NotImplementedError

	def list_products(self, client):
		raise NotImplementedError

	def list_payment_methods(self, client):
		raise NotImplementedError

	def list_taxes(self, client):
		raise NotImplementedError

	def list_sales(self, client, from_date, to_date, branch_id=None):
		"""Return an iterable of canonical sales line dicts."""
		raise NotImplementedError


class PendingAdapter(BaseAdapter):
	"""Placeholder: every operation explains that the live API is not verified."""

	MESSAGE = (
		"The Foodics API adapter has not been implemented yet. Live calls stay disabled "
		"until the official Foodics API documentation and authentication are verified."
	)

	def _blocked(self, *args, **kwargs):
		raise FoodicsNotReadyError(self.MESSAGE)

	build_headers = test_connection = list_branches = list_products = _blocked
	list_payment_methods = list_taxes = list_sales = _blocked
