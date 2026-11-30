"""Authentication handler: reads credentials from Foodics Settings only."""

import frappe
from frappe.utils import get_datetime, now_datetime

from bizloom_foodics_connector.integrations.foodics.exceptions import FoodicsAuthError


class AuthHandler:
	def __init__(self, settings):
		self.settings = settings

	@property
	def secrets(self) -> list:
		"""Values that must never appear in logs."""
		return [
			self.settings.get_password("access_token", raise_exception=False),
			self.settings.get_password("refresh_token", raise_exception=False),
		]

	def get_access_token(self) -> str:
		token = self.settings.get_password("access_token", raise_exception=False)
		if not token:
			raise FoodicsAuthError("No access token is configured in Foodics Settings.")
		if self.is_expired():
			raise FoodicsAuthError(
				"The Foodics access token has expired. Update it in Foodics Settings."
			)
		return token

	def is_expired(self) -> bool:
		expiry = self.settings.get("token_expiry")
		return bool(expiry) and get_datetime(expiry) <= now_datetime()

	def refresh(self):
		# The refresh flow is defined by the Foodics docs, which are not yet verified.
		from bizloom_foodics_connector.integrations.foodics.exceptions import FoodicsNotReadyError

		raise FoodicsNotReadyError("Token refresh is not implemented until the Foodics auth flow is verified.")
