# Copyright (c) 2026, Omnexa and contributors
# License: MIT

import frappe
from frappe import _


def get_context(context):
	context.no_cache = 1
	context.title = _("External Portal Links")
	
	# Get all external portal links
	context.links = frappe.get_all(
		"External Portal Link",
		fields=[
			"name",
			"app_name",
			"role_name",
			"portal_type",
			"portal_title",
			"external_url",
			"is_active",
			"open_in_new_tab",
			"icon",
			"priority",
			"description"
		],
		order_by="app_name, priority DESC, portal_title"
	)
	
	# Get available applications
	context.apps = frappe.get_all(
		"Installed Application",
		fields=["app_name", "app_version"],
		order_by="app_name"
	)
	
	# Get available roles
	context.roles = frappe.get_all(
		"Role",
		fields=["name", "role_name"],
		order_by="name"
	)
	
	# Portal types
	context.portal_types = [
		"Customer",
		"Supplier", 
		"Doctor",
		"Patient",
		"Loan",
		"Store",
		"Activity Site",
		"Custom"
	]
	
	return context
