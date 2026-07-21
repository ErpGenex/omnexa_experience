# Copyright (c) 2026, Omnexa and contributors
# License: MIT

import frappe
from frappe.model.document import Document


class ExternalPortalLink(Document):
	def validate(self):
		self.validate_url()

	def validate_url(self):
		if self.external_url:
			if not self.external_url.startswith(("http://", "https://")):
				frappe.throw("External URL must start with http:// or https://")

	def before_save(self):
		if not self.portal_title:
			self.portal_title = f"{self.app_name} - {self.portal_type}"
