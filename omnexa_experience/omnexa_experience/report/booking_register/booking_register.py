# Copyright (c) 2026, ErpGenEx
# Auto-generated Global Excellence report pack

import frappe
from frappe import _


def execute(filters=None):
	data = frappe.db.sql(
		"""
		SELECT `name`, `company`, `branch`, `commerce_segment`, `bookable_resource`, `start_datetime`
		FROM `tabBooking`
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
		{"label": _("Bookable Resource"), "fieldname": "bookable_resource", "fieldtype": "Link", "width": 120},
		{"label": _("Start"), "fieldname": "start_datetime", "fieldtype": "Data", "width": 120}
	]
	return columns, data
