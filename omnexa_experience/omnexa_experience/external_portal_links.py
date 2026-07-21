# Copyright (c) 2026, Omnexa and contributors
# License: MIT

import frappe
from frappe import _


@frappe.whitelist()
def get_external_portal_links():
	"""
	Get external portal links for the current user based on their roles
	Returns a list of active external portal links for apps the user has access to
	"""
	user_roles = frappe.get_roles()
	
	links = frappe.get_all(
		"External Portal Link",
		filters={
			"is_active": 1,
			"role_name": ["in", user_roles]
		},
		fields=[
			"name",
			"app_name",
			"role_name",
			"portal_type",
			"portal_title",
			"external_url",
			"open_in_new_tab",
			"icon",
			"priority",
			"description"
		],
		order_by="priority DESC, portal_title ASC"
	)
	
	# Build dynamic URLs using the current site's base URL
	for link in links:
		if link.external_url and not link.external_url.startswith(("http://", "https://")):
			# If it's a relative path, build full URL from current request
			if frappe.request:
				base_url = f"{frappe.request.scheme}://{frappe.request.host}"
				if frappe.request.port and frappe.request.port not in [80, 443]:
					base_url += f":{frappe.request.port}"
				link.external_url = f"{base_url}{link.external_url}"
	
	return links


@frappe.whitelist()
def get_external_portal_links_by_app(app_name):
	"""
	Get external portal links for a specific application
	"""
	links = frappe.get_all(
		"External Portal Link",
		filters={
			"is_active": 1,
			"app_name": app_name
		},
		fields=[
			"name",
			"app_name",
			"role_name",
			"portal_type",
			"portal_title",
			"external_url",
			"open_in_new_tab",
			"icon",
			"priority",
			"description"
		],
		order_by="priority DESC, portal_title ASC"
	)
	
	return links


@frappe.whitelist()
def get_external_portal_links_by_role(role_name):
	"""
	Get external portal links for a specific role
	"""
	links = frappe.get_all(
		"External Portal Link",
		filters={
			"is_active": 1,
			"role_name": role_name
		},
		fields=[
			"name",
			"app_name",
			"role_name",
			"portal_type",
			"portal_title",
			"external_url",
			"open_in_new_tab",
			"icon",
			"priority",
			"description"
		],
		order_by="priority DESC, portal_title ASC"
	)
	
	return links


def get_dynamic_portal_url(portal_type, site=None):
	"""
	Build dynamic portal URL based on the current site's configuration
	This ensures URLs automatically capture the correct site URL and port
	"""
	if not frappe.request:
		return None
	
	base_url = f"{frappe.request.scheme}://{frappe.request.host}"
	if frappe.request.port and frappe.request.port not in [80, 443]:
		base_url += f":{frappe.request.port}"
	
	portal_paths = {
		"customer": "/portal/customer",
		"supplier": "/portal/supplier",
		"doctor": "/portal/doctor",
		"patient": "/portal/patient",
		"loan": "/portal/loan",
		"store": "/store",
	}
	
	path = portal_paths.get(portal_type, f"/portal/{portal_type}")
	
	if site:
		return f"{base_url}{path}?site={site}"
	
	return f"{base_url}{path}"
