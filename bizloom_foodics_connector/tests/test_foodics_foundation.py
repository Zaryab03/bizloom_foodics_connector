import frappe
from frappe.tests.utils import FrappeTestCase

from bizloom_foodics_connector.integrations import foodics
from bizloom_foodics_connector.integrations.foodics.client import FoodicsClient
from bizloom_foodics_connector.integrations.foodics.exceptions import FoodicsNotReadyError
from bizloom_foodics_connector.utils.security import redact

DOCTYPES = [
	"Foodics Settings",
	"Foodics Branch Mapping",
	"Foodics Product Mapping",
	"Foodics Payment Mapping",
	"Foodics Tax Mapping",
	"Foodics Sync Log",
	"Foodics Sales Batch",
	"Foodics Sales Summary",
	"Foodics Inventory Sync",
]
ROLES = ["Foodics Integration Manager", "Foodics Integration User", "Foodics Integration Viewer"]


def first(doctype, filters):
	return frappe.db.get_value(doctype, filters, "name")


class FoodicsTestBase(FrappeTestCase):
	@classmethod
	def setUpClass(cls):
		super().setUpClass()
		cls.company = first("Company", {"name": "_Test Company"}) or first("Company", {})
		cls.warehouse = first("Warehouse", {"company": cls.company, "is_group": 0, "disabled": 0})
		cls.cost_center = first("Cost Center", {"company": cls.company, "is_group": 0, "disabled": 0})
		cls.other_warehouse = frappe.db.get_value(
			"Warehouse", {"company": ("!=", cls.company), "is_group": 0, "disabled": 0}, "name"
		)
		cls.ledger = first("Account", {"company": cls.company, "is_group": 0, "disabled": 0})
		cls.group_account = first("Account", {"company": cls.company, "is_group": 1})
		cls.item = first("Item", {"disabled": 0})
		if not all([cls.warehouse, cls.cost_center, cls.ledger, cls.group_account, cls.item]):
			raise frappe.SkipTest("Test data (warehouse/cost center/accounts/item) not available on site")

	def tearDown(self):
		frappe.set_user("Administrator")
		frappe.db.rollback()

	def branch(self, bid="T-BR-1", **kw):
		d = {
			"doctype": "Foodics Branch Mapping",
			"foodics_branch_id": bid,
			"foodics_branch_name": "Test Branch",
			"erpnext_company": self.company,
			"erpnext_warehouse": self.warehouse,
			"erpnext_cost_center": self.cost_center,
			"enabled": 1,
		}
		d.update(kw)
		return frappe.get_doc(d)


class TestInstallation(FoodicsTestBase):
	def test_app_installed(self):
		self.assertIn("bizloom_foodics_connector", frappe.get_installed_apps())

	def test_module_and_doctypes(self):
		self.assertEqual(frappe.db.get_value("Module Def", "Foodics Integration", "app_name"), "bizloom_foodics_connector")
		for dt in DOCTYPES:
			self.assertEqual(frappe.db.get_value("DocType", dt, "module"), "Foodics Integration", dt)

	def test_workspace(self):
		ws = frappe.get_doc("Workspace", "Foodics Integration")
		links = {s.link_to for s in ws.shortcuts}
		self.assertTrue(set(DOCTYPES) <= links)

	def test_roles_exist(self):
		for r in ROLES:
			self.assertTrue(frappe.db.exists("Role", r), r)

	def test_no_system_manager_perms(self):
		for dt in DOCTYPES:
			roles = {p.role for p in frappe.get_meta(dt).permissions}
			self.assertEqual(roles, set(ROLES), dt)


class TestMappingValidation(FoodicsTestBase):
	def test_mandatory_fields(self):
		with self.assertRaises(frappe.MandatoryError):
			frappe.get_doc({"doctype": "Foodics Branch Mapping", "foodics_branch_id": "X", "enabled": 0}).insert()

	def test_branch_valid_and_enabled_requires_links(self):
		self.branch().insert()
		with self.assertRaises(frappe.ValidationError):
			self.branch("T-BR-2", erpnext_warehouse=None).insert()
		with self.assertRaises(frappe.ValidationError):
			self.branch("T-BR-3", erpnext_cost_center=None).insert()

	def test_branch_disabled_allows_incomplete(self):
		self.branch("T-BR-4", enabled=0, erpnext_warehouse=None, erpnext_cost_center=None).insert()

	def test_branch_warehouse_company_mismatch(self):
		if not self.other_warehouse:
			self.skipTest("no warehouse in another company")
		with self.assertRaises(frappe.ValidationError):
			self.branch("T-BR-5", erpnext_warehouse=self.other_warehouse).insert()

	def test_branch_id_unique(self):
		self.branch().insert()
		with self.assertRaises(frappe.DuplicateEntryError):
			self.branch().insert()

	def test_product_mapping(self):
		with self.assertRaises(frappe.ValidationError):
			frappe.get_doc({"doctype": "Foodics Product Mapping", "foodics_product_id": "P1", "foodics_product_name": "Latte", "enabled": 1}).insert()
		p = frappe.get_doc({"doctype": "Foodics Product Mapping", "foodics_product_id": "P1", "foodics_product_name": "Latte", "foodics_sku": "SKU-1", "erpnext_item": self.item, "enabled": 1}).insert()
		self.assertTrue(p.uom and p.item_group)  # auto-filled from the Item
		with self.assertRaises(frappe.ValidationError):  # duplicate SKU
			frappe.get_doc({"doctype": "Foodics Product Mapping", "foodics_product_id": "P2", "foodics_product_name": "Other", "foodics_sku": "SKU-1", "erpnext_item": self.item}).insert()

	def test_payment_mapping(self):
		base = {"doctype": "Foodics Payment Mapping", "foodics_payment_method_id": "PM1", "foodics_payment_method_name": "Visa", "payment_type": "Card", "enabled": 1}
		with self.assertRaises(frappe.ValidationError):  # no account
			frappe.get_doc(base).insert()
		with self.assertRaises(frappe.ValidationError):  # card needs clearing account
			frappe.get_doc({**base, "erpnext_account": self.ledger}).insert()
		with self.assertRaises(frappe.ValidationError):  # group account
			frappe.get_doc({**base, "erpnext_account": self.group_account, "clearing_account": self.ledger}).insert()
		frappe.get_doc({**base, "erpnext_account": self.ledger, "clearing_account": self.ledger}).insert()

	def test_tax_mapping(self):
		base = {"doctype": "Foodics Tax Mapping", "foodics_tax_id": "T1", "foodics_tax_name": "VAT", "enabled": 0}
		with self.assertRaises(frappe.ValidationError):
			frappe.get_doc({**base, "tax_rate": 150}).insert()
		frappe.get_doc({**base, "tax_rate": 15}).insert()


class TestDuplicatesAndBatches(FoodicsTestBase):
	def setUp(self):
		self.branch("T-BR-D").insert()

	def batch(self, **kw):
		d = {"doctype": "Foodics Sales Batch", "company": self.company, "branch": "T-BR-D", "business_date": "2026-01-01", "integration_mode": "Demo", "gross_sales": 100, "discounts": 10, "vat": 13.5}
		d.update(kw)
		return frappe.get_doc(d)

	def test_batch_totals_and_duplicate(self):
		b = self.batch(foodics_reference="REF-1").insert()
		self.assertEqual((b.net_sales, b.total_sales), (90, 103.5))
		self.assertEqual(b.batch_id, b.name)
		with self.assertRaises(frappe.ValidationError):
			self.batch().insert()  # same branch/date/mode
		with self.assertRaises(frappe.ValidationError):
			self.batch(business_date="2026-01-02", foodics_reference="REF-1").insert()  # same reference
		self.batch(business_date="2026-01-03").insert()

	def test_batch_rejects_disabled_branch(self):
		frappe.db.set_value("Foodics Branch Mapping", "T-BR-D", "enabled", 0)
		with self.assertRaises(frappe.ValidationError):
			self.batch().insert()

	def test_summary_duplicate(self):
		row = {"doctype": "Foodics Sales Summary", "foodics_transaction_id": "TX1", "foodics_order_id": "O1", "business_date": "2026-01-01", "gross_amount": 10, "tax": 1}
		s = frappe.get_doc(row).insert()
		self.assertEqual(s.total_amount, 11)
		with self.assertRaises(frappe.ValidationError):
			frappe.get_doc(row).insert()


class TestSecurity(FoodicsTestBase):
	def make_user(self, role):
		email = f"{role.split()[-1].lower()}.foodics.test@example.com"
		if not frappe.db.exists("User", email):
			frappe.get_doc({"doctype": "User", "email": email, "first_name": "T", "send_welcome_email": 0, "roles": [{"role": role}]}).insert(ignore_permissions=True)
		return email

	def settings(self):
		s = frappe.get_doc("Foodics Settings")
		s.company = self.company
		s.integration_name = "Test"
		return s

	def test_credentials_stored_encrypted_and_not_exposed(self):
		s = self.settings()
		s.access_token = "tok-SECRET-123456"
		s.save()
		self.assertNotEqual(frappe.db.get_single_value("Foodics Settings", "access_token"), "tok-SECRET-123456")
		self.assertEqual(frappe.get_doc("Foodics Settings").get_password("access_token"), "tok-SECRET-123456")
		self.assertNotIn("tok-SECRET-123456", frappe.as_json(frappe.get_doc("Foodics Settings").as_dict()))

	def test_redaction(self):
		self.assertNotIn("abc123XYZ", redact("Authorization: Bearer abc123XYZ failed"))
		self.assertNotIn("topsecret", redact("boom topsecret boom", secrets=["topsecret"]))

	def test_live_mode_requires_https_and_token(self):
		s = self.settings()
		s.integration_mode, s.enabled, s.api_base_url = "Live", 1, "http://example.invalid"
		with self.assertRaises(frappe.ValidationError):
			s.save()

	def test_viewer_cannot_write_or_run_actions(self):
		viewer = self.make_user("Foodics Integration Viewer")
		frappe.set_user(viewer)
		try:
			self.assertFalse(frappe.has_permission("Foodics Branch Mapping", "write"))
			self.assertTrue(frappe.has_permission("Foodics Branch Mapping", "read"))
			with self.assertRaises(frappe.PermissionError):
				frappe.get_doc("Foodics Settings").test_connection()
		finally:
			frappe.set_user("Administrator")

	def test_user_and_manager_permissions(self):
		user = self.make_user("Foodics Integration User")
		frappe.set_user(user)
		try:
			self.assertTrue(frappe.has_permission("Foodics Branch Mapping", "create"))
			self.assertFalse(frappe.has_permission("Foodics Branch Mapping", "delete"))
			self.assertFalse(frappe.has_permission("Foodics Settings", "write"))
		finally:
			frappe.set_user("Administrator")

	def test_no_network_until_verified(self):
		self.assertFalse(foodics.LIVE_API_VERIFIED)
		client = FoodicsClient(self.settings())
		with self.assertRaises(FoodicsNotReadyError):
			client.get_branches()
		with self.assertRaises(FoodicsNotReadyError):
			client.requests.request("GET", "anything")
