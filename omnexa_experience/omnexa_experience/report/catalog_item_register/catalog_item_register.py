# Copyright (c) 2026, ErpGenEx
# Auto-generated Global Excellence report pack

import frappe
from frappe import _


def execute(filters=None):
	data = frappe.db.sql(
		"""
		SELECT `name`, `company`, `branch`, `commerce_segment`, `slug`, `item_type`
		FROM `tabCatalog Item`
		ORDER BY modified DESC
		LIMIT 500
		""",
		as_dict=True,
	)
	columns = [
		{"label": _("Name"), "fieldname": "name", "fieldtype": "Link", "width": 140},
		{"label": _("Company"), "fieldname": "company", "fieldtype": "Link", "width": 120},
		{"label": _("Branch"), "fieldname": "branch", "fieldtype": "Link", "width": 120},
		{"label": _("Commerce segment"), "fieldname": "commerce_segment", "fieldtype": "Select", "width": 120},
		{"label": _("Slug"), "fieldname": "slug", "fieldtype": "Data", "width": 120},
		{"label": _("Item Type"), "fieldname": "item_type", "fieldtype": "Select", "width": 120}
	]
	return columns, data
