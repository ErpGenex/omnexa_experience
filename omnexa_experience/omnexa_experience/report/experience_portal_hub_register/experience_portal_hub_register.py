# Copyright (c) 2026, ErpGenEx
# Auto-generated Global Excellence report pack

import frappe
from frappe import _


def execute(filters=None):
	data = frappe.db.sql(
		"""
		SELECT `name`, `company`, `branch`, `is_enabled`, `site_slug`
		FROM `tabExperience Portal Hub`
		ORDER BY modified DESC
		LIMIT 500
		""",
		as_dict=True,
	)
	columns = [
		{"label": _("Name"), "fieldname": "name", "fieldtype": "Link", "width": 140},
		{"label": _("Company"), "fieldname": "company", "fieldtype": "Link", "width": 120},
		{"label": _("Branch"), "fieldname": "branch", "fieldtype": "Link", "width": 120},
		{"label": _("Enable public portal"), "fieldname": "is_enabled", "fieldtype": "Check", "width": 120},
		{"label": _("Site slug"), "fieldname": "site_slug", "fieldtype": "Data", "width": 120}
	]
	return columns, data
