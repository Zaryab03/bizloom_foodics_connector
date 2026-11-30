import frappe

ROLES = (
	"Foodics Integration Manager",
	"Foodics Integration User",
	"Foodics Integration Viewer",
)


def create_roles():
	"""Idempotently create the integration roles."""
	for role in ROLES:
		if not frappe.db.exists("Role", role):
			frappe.get_doc({"doctype": "Role", "role_name": role, "desk_access": 1}).insert(
				ignore_permissions=True
			)


def after_install():
	create_roles()
	frappe.db.commit()
