"""Helpers that keep credentials out of logs, errors and API responses."""

import re

import frappe

REDACTED = "[REDACTED]"

_PATTERNS = [
	re.compile(r"(?i)(bearer\s+)[A-Za-z0-9\-._~+/=]+"),
	re.compile(r"(?i)((?:access|refresh)[_-]?token[\"'\s:=]+)[A-Za-z0-9\-._~+/=]+"),
	re.compile(r"(?i)(authorization[\"'\s:=]+)[^\s,;\"']+"),
]


def redact(text, secrets=None) -> str:
	"""Return ``text`` with known secrets and token-like patterns removed."""
	text = "" if text is None else str(text)
	for secret in secrets or []:
		if secret and len(str(secret)) >= 4:
			text = text.replace(str(secret), REDACTED)
	for pattern in _PATTERNS:
		text = pattern.sub(lambda m: f"{m.group(1)}{REDACTED}", text)
	return text


def safe_error(exc: BaseException, secrets=None) -> str:
	"""A log-safe, single-string description of an exception."""
	return redact(f"{type(exc).__name__}: {exc}", secrets)[:5000]


ALLOWED_ROLES = (
	"Foodics Integration Manager",
	"Foodics Integration User",
)


def require_integration_role(manager_only: bool = False):
	"""Server-side role gate used by every whitelisted method."""
	# Not frappe.only_for: that helper is bypassed in test mode, which would hide regressions.
	if frappe.session.user == "Administrator":
		return
	allowed = ALLOWED_ROLES[:1] if manager_only else ALLOWED_ROLES
	if set(allowed).isdisjoint(frappe.get_roles()):
		frappe.throw(
			"This action requires one of the roles: " + ", ".join(allowed),
			frappe.PermissionError,
			title="Not Permitted",
		)
