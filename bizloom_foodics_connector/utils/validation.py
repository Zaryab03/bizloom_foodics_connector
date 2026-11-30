import frappe
from frappe import _


def check_account(account, label, company=None):
	if not account:
		return
	row = frappe.db.get_value("Account", account, ["is_group", "disabled", "company"], as_dict=True)
	if not row:
		frappe.throw(_("{0} {1} does not exist.").format(label, account))
	if row.is_group:
		frappe.throw(_("{0} {1} is a group account. Select a ledger account.").format(label, account))
	if row.disabled:
		frappe.throw(_("{0} {1} is disabled.").format(label, account))
	if company and row.company != company:
		frappe.throw(_("{0} {1} belongs to {2}, not {3}.").format(label, account, row.company, company))


def require_when_enabled(doc, fields: dict):
	"""Throw if an enabled mapping lacks any of the given fieldname: label pairs."""
	if not doc.enabled:
		return
	missing = [label for fn, label in fields.items() if not doc.get(fn)]
	if missing:
		frappe.throw(
			_("{0} is mandatory when the mapping is enabled.").format(", ".join(missing)),
			title=_("Missing Mapping"),
		)
