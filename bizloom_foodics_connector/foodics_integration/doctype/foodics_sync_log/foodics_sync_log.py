import frappe
from frappe.model.document import Document

from bizloom_foodics_connector.utils.security import redact


class FoodicsSyncLog(Document):
	def autoname(self):
		from frappe.model.naming import make_autoname

		self.name = make_autoname("FSL-.YY.MM.-.#####", self.doctype)
		self.sync_id = self.name

	def validate(self):
		# Defence in depth: never persist token-like strings.
		self.error_message = redact(self.error_message) if self.error_message else self.error_message
