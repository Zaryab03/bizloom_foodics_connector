"""HTTP request handler: timeouts, rate-limit back-off, error mapping.

Only reachable once ``LIVE_API_VERIFIED`` is True.
"""

import time

import requests

from bizloom_foodics_connector.integrations import foodics as foodics_pkg
from bizloom_foodics_connector.integrations.foodics.exceptions import (
	FoodicsNotReadyError,
	FoodicsRateLimitError,
	FoodicsRequestError,
	FoodicsResponseError,
)
from bizloom_foodics_connector.utils.security import redact

DEFAULT_TIMEOUT = (5, 30)  # connect, read (seconds)
MAX_RATE_LIMIT_RETRIES = 3
MAX_BACKOFF_SECONDS = 60


class RequestHandler:
	def __init__(self, base_url: str, secrets=None, timeout=DEFAULT_TIMEOUT):
		self.base_url = (base_url or "").rstrip("/")
		self.secrets = secrets or []
		self.timeout = timeout

	def request(self, method: str, path: str, headers=None, params=None, json=None) -> dict:
		if not foodics_pkg.LIVE_API_VERIFIED:
			raise FoodicsNotReadyError(
				"Live Foodics API access is disabled until the official API documentation "
				"and authentication requirements are verified."
			)
		if not self.base_url:
			raise FoodicsRequestError("API Base URL is not configured.")
		url = f"{self.base_url}/{path.lstrip('/')}"

		for attempt in range(MAX_RATE_LIMIT_RETRIES + 1):
			try:
				resp = requests.request(
					method, url, headers=headers, params=params, json=json, timeout=self.timeout
				)
			except requests.RequestException as exc:
				raise FoodicsRequestError(redact(f"Request failed: {exc}", self.secrets)) from None

			if resp.status_code == 429:
				if attempt >= MAX_RATE_LIMIT_RETRIES:
					raise FoodicsRateLimitError("Foodics rate limit persisted after retries.", 429)
				time.sleep(self._retry_after(resp, attempt))
				continue
			if resp.status_code >= 400:
				raise FoodicsRequestError(
					redact(f"HTTP {resp.status_code}: {resp.text[:300]}", self.secrets), resp.status_code
				)
			try:
				body = resp.json()
			except ValueError:
				raise FoodicsResponseError("Foodics returned a non-JSON response.") from None
			if not isinstance(body, dict):
				raise FoodicsResponseError("Unexpected response structure from Foodics.")
			return body

	@staticmethod
	def _retry_after(resp, attempt: int) -> float:
		try:
			return min(float(resp.headers.get("Retry-After")), MAX_BACKOFF_SECONDS)
		except (TypeError, ValueError):
			return min(2**attempt, MAX_BACKOFF_SECONDS)
