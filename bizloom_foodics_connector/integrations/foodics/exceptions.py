class FoodicsError(Exception):
	"""Base class for all Foodics integration errors."""


class FoodicsNotReadyError(FoodicsError):
	"""Live API access is not enabled: endpoints/auth have not been verified yet."""


class FoodicsAuthError(FoodicsError):
	"""Missing, expired or rejected credentials."""


class FoodicsRequestError(FoodicsError):
	"""Transport-level or HTTP error talking to Foodics."""

	def __init__(self, message, status_code=None):
		super().__init__(message)
		self.status_code = status_code


class FoodicsRateLimitError(FoodicsRequestError):
	"""HTTP 429 persisted after the allowed retries."""


class FoodicsResponseError(FoodicsError):
	"""Response body did not match the expected structure."""
