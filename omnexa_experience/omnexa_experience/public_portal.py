# Copyright (c) 2026, Omnexa and contributors
# License: MIT

"""Unified multi-vertical public portal APIs."""

from __future__ import annotations

import frappe
from frappe import _
from frappe.utils import get_url

from omnexa_experience.omnexa_experience.activity_sites import build_activity_site_url
from omnexa_experience.omnexa_experience.portal_adapters import get_sub_portal_dashboard, get_vertical_snapshot
from omnexa_experience.omnexa_experience.portal_registry import (
	activity_profile,
	get_company_business_activity,
	list_active_sub_portals,
	list_active_verticals,
	primary_vertical_id_for_activity,
	sub_portal_by_id,
	vertical_by_id,
)


def _hub_doc(company: str):
	if not frappe.db.exists("Experience Portal Hub", company):
		return None
	doc = frappe.get_doc("Experience Portal Hub", company)
	if not doc.is_enabled:
		frappe.throw(_("Portal is disabled for this company."))
	return doc


def _default_portal_context() -> dict | None:
	"""Resolve tenant when /portal is opened without ?site= or ?company=."""
	if frappe.db.exists("DocType", "Experience Portal Hub"):
		hubs = frappe.get_all(
			"Experience Portal Hub",
			filters={"is_enabled": 1},
			fields=["company", "default_branch", "site_slug"],
			order_by="modified desc",
			limit=1,
		)
		if hubs:
			row = hubs[0]
			return {
				"company": row.company,
				"branch": row.default_branch or frappe.db.get_value("Branch", {"company": row.company}, "name"),
				"site_slug": row.site_slug,
			}

	company = (
		frappe.defaults.get_global_default("company")
		or frappe.db.get_value("Company", {}, "name", order_by="creation asc")
	)
	if not company:
		return None

	branch = frappe.db.get_value("Branch", {"company": company}, "name", order_by="creation asc")
	site_slug = None
	if frappe.db.exists("DocType", "Experience Portal Hub"):
		site_slug = frappe.db.get_value(
			"Experience Portal Hub",
			{"company": company, "is_enabled": 1},
			"site_slug",
		)
	return {"company": company, "branch": branch, "site_slug": site_slug}


def resolve_portal(*, site: str | None = None, company: str | None = None, branch: str | None = None) -> dict:
	if site:
		row = frappe.db.get_value(
			"Experience Portal Hub",
			{"site_slug": site.strip().lower(), "is_enabled": 1},
			["name", "company", "default_branch"],
			as_dict=True,
		)
		if not row:
			frappe.throw(_("Portal not found or disabled."), frappe.DoesNotExistError)
		return {
			"company": row.company,
			"branch": branch or row.default_branch,
			"site_slug": site.strip().lower(),
		}

	if company:
		if not frappe.db.exists("Company", company):
			frappe.throw(_("Company not found."))
		hub = frappe.db.get_value(
			"Experience Portal Hub",
			{"company": company, "is_enabled": 1},
			["site_slug", "default_branch"],
			as_dict=True,
		)
		return {
			"company": company,
			"branch": branch or (hub.default_branch if hub else frappe.db.get_value("Branch", {"company": company}, "name")),
			"site_slug": hub.site_slug if hub else None,
		}

	ctx = _default_portal_context()
	if ctx:
		if branch:
			ctx["branch"] = branch
		return ctx

	frappe.throw(_("Site slug or company is required."))


def build_portal_urls(
	*,
	company: str,
	site_slug: str | None = None,
	branch: str | None = None,
	activity: str | None = None,
) -> dict:
	q = f"site={site_slug}" if site_slug else f"company={company}"
	suffix = f"?{q}"
	# Use dynamic URL from request to capture correct port automatically
	if frappe.request and frappe.request.url:
		from urllib.parse import urlparse
		parsed = urlparse(frappe.request.url)
		base = f"{parsed.scheme}://{parsed.netloc}/portal"
	else:
		base = get_url("/portal")
	urls = {
		"home": f"{base}{suffix}",
		"patient": f"{base}/patient{suffix}",
		"customer": f"{base}/customer{suffix}",
		"doctor": f"{base}/doctor{suffix}",
		"supplier": f"{base}/supplier{suffix}",
		"loan": f"{base}/loan{suffix}",
	}
	urls["activity_site"] = build_activity_site_url(
		company=company,
		activity=activity,
		branch=branch,
		site_slug=site_slug,
	)
	return urls


@frappe.whitelist(allow_guest=True)
def get_portal_config(site: str | None = None, company: str | None = None, branch: str | None = None) -> dict:
	ctx = resolve_portal(site=site, company=company, branch=branch)
	company = ctx["company"]
	branch = ctx.get("branch")
	hub = _hub_doc(company)
	if not hub:
		activity = get_company_business_activity(company)
		profile = activity_profile(activity)
		return {
			"company": company,
			"branch": branch,
			"business_activity": activity,
			"layout_mode": "single_activity",
			"primary_vertical": primary_vertical_id_for_activity(activity),
			"portal_name_ar": company,
			"portal_name_en": company,
			"tagline_ar": profile.get("tagline_ar"),
			"tagline_en": profile.get("tagline_en"),
			"hero_text_ar": profile.get("hero_ar"),
			"hero_text_en": profile.get("hero_en"),
			"primary_color": profile.get("accent", "#003366"),
			"verticals": [],
			"sub_portals": [],
			"urls": build_portal_urls(
				company=company,
				site_slug=ctx.get("site_slug"),
				branch=branch,
				activity=activity,
			),
			"is_configured": False,
		}

	activity = get_company_business_activity(company)
	profile = activity_profile(activity)
	verticals = list_active_verticals(hub)
	sub_portals = list_active_sub_portals(hub, verticals)
	primary_vertical = primary_vertical_id_for_activity(activity) or (verticals[0]["id"] if len(verticals) == 1 else "")
	urls = build_portal_urls(
		company=company,
		site_slug=hub.site_slug,
		branch=branch,
		activity=activity,
	)

	# Legacy alias for healthcare hospital site
	if urls.get("activity_site") and activity == "Healthcare":
		urls["hospital"] = urls["activity_site"]
	elif activity == "Education":
		urls["student_portal"] = "/app/education-student-portal"
		urls["parent_portal"] = "/app/education-parent-mobile"
		urls["faculty_portal"] = "/app/education-teacher-gradebook"
		urls["education_site"] = urls.get("activity_site")
	elif branch and "omnexa_healthcare" in frappe.get_installed_apps():
		hospital_slug = frappe.db.get_value("Healthcare Branch Website", {"branch": branch, "is_enabled": 1}, "site_slug")
		if hospital_slug:
			urls["hospital"] = get_url(f"/hospital?site={hospital_slug}")

	return {
		"company": company,
		"branch": branch,
		"site_slug": hub.site_slug,
		"business_activity": activity,
		"layout_mode": "single_activity",
		"primary_vertical": primary_vertical,
		"portal_name_ar": hub.portal_name_ar or company,
		"portal_name_en": hub.portal_name_en or company,
		"tagline_ar": hub.tagline_ar or profile.get("tagline_ar"),
		"tagline_en": hub.tagline_en or profile.get("tagline_en"),
		"hero_text_ar": profile.get("hero_ar"),
		"hero_text_en": profile.get("hero_en"),
		"logo": hub.portal_logo,
		"primary_color": hub.primary_color or profile.get("accent") or "#003366",
		"contact": {"phone": hub.contact_phone, "email": hub.contact_email},
		"verticals": verticals,
		"sub_portals": sub_portals,
		"urls": urls,
		"is_configured": True,
	}


@frappe.whitelist(allow_guest=True)
def get_vertical_page(site: str | None = None, company: str | None = None, branch: str | None = None, vertical: str | None = None) -> dict:
	if not vertical or not vertical_by_id(vertical):
		frappe.throw(_("Unknown business activity."))
	ctx = resolve_portal(site=site, company=company, branch=branch)
	return get_vertical_snapshot(vertical_id=vertical, company=ctx["company"], branch=ctx.get("branch"))


@frappe.whitelist()
def get_sub_portal_home(
	site: str | None = None,
	company: str | None = None,
	branch: str | None = None,
	sub_portal: str | None = None,
) -> dict:
	if frappe.session.user == "Guest":
		frappe.throw(_("Login required."), frappe.AuthenticationError)
	if not sub_portal or not sub_portal_by_id(sub_portal):
		frappe.throw(_("Unknown sub-portal."))
	ctx = resolve_portal(site=site, company=company, branch=branch)
	return get_sub_portal_dashboard(
		sub_portal=sub_portal,
		company=ctx["company"],
		branch=ctx.get("branch"),
		user=frappe.session.user,
	)


_WEBSITE_VERTICAL_MAP = {
	"hospital": "healthcare",
	"healthcare": "healthcare",
	"healthcare-booking": "healthcare",
	"tourism": "tourism",
	"stay": "tourism",
	"trading": "trading",
	"agriculture": "agriculture",
	"farm": "agriculture",
	"restaurant": "restaurant",
	"menu": "restaurant",
	"car-rental": "car_rental",
	"nursery": "education",
	"education": "education",
	"campus": "education",
	"construction": "construction",
	"build": "construction",
	"manufacturing": "manufacturing",
	"factory": "manufacturing",
	"engineering": "engineering",
	"engineering-site": "engineering",
	"realestate": "property",
	"property": "property",
	"maintenance": "services",
	"services-site": "services",
	"finance-site": "finance",
	"portal": "",
}


@frappe.whitelist()
def get_website_portal_dashboard(
	vertical: str | None = None,
	sub_portal: str | None = None,
	site: str | None = None,
	company: str | None = None,
	branch: str | None = None,
) -> dict:
	"""Unified live payload for Next.js customer control panels on public sites."""
	user = frappe.session.user
	if not user or user == "Guest":
		frappe.throw(_("Login required."), frappe.AuthenticationError)

	slug = (vertical or "").strip().lower().strip("/")
	vertical_id = _WEBSITE_VERTICAL_MAP.get(slug, slug.replace("-", "_"))

	# Infer sub-portal from path slug when not provided
	requested_sub = (sub_portal or "").strip().lower()
	if not requested_sub:
		if slug in {"hospital", "healthcare"} or "patient" in slug:
			requested_sub = "patient"
		elif "doctor" in slug:
			requested_sub = "doctor"
		elif "supplier" in slug:
			requested_sub = "supplier"
		else:
			requested_sub = "customer"
	if not sub_portal_by_id(requested_sub):
		requested_sub = "customer"

	ctx = resolve_portal(site=site, company=company, branch=branch)
	company_name = ctx["company"]
	branch_name = ctx.get("branch")

	dashboard = get_sub_portal_dashboard(
		sub_portal=requested_sub,
		company=company_name,
		branch=branch_name,
		user=user,
	)
	snapshot = {}
	if vertical_id and vertical_by_id(vertical_id):
		snapshot = get_vertical_snapshot(
			vertical_id=vertical_id,
			company=company_name,
			branch=branch_name,
		)

	# Ensure every vertical panel has working deep links (not design-only)
	fallback_actions = {
		"healthcare": [
			{"label": "Hospital website", "url": "/hospital"},
			{"label": "Book appointment", "url": "/hospital/booking"},
			{"label": "Find doctors", "url": "/hospital/doctors"},
		],
		"tourism": [
			{"label": "Tourism website", "url": "/tourism"},
			{"label": "Browse stay", "url": "/stay"},
		],
		"education": [
			{"label": "Education website", "url": "/education"},
			{"label": "Apply online", "url": "/education/apply"},
			{"label": "Programs", "url": "/education/programs"},
		],
		"trading": [{"label": "Trading website", "url": "/trading"}],
		"agriculture": [{"label": "Agriculture website", "url": "/agriculture"}],
		"restaurant": [{"label": "Restaurant website", "url": "/restaurant"}],
		"car_rental": [{"label": "Car rental website", "url": "/car-rental"}],
		"construction": [
			{"label": "Construction website", "url": "/construction"},
			{"label": "Apply", "url": "/construction/apply"},
		],
		"manufacturing": [{"label": "Manufacturing website", "url": "/manufacturing"}],
		"engineering": [{"label": "Engineering website", "url": "/engineering"}],
		"property": [{"label": "Property website", "url": "/property"}],
		"services": [{"label": "Maintenance website", "url": "/maintenance"}],
	}
	if not isinstance(snapshot, dict):
		snapshot = {}
	actions = list(snapshot.get("actions") or [])
	existing_urls = {a.get("url") for a in actions if isinstance(a, dict)}
	for action in fallback_actions.get(vertical_id, [{"label": "Home", "url": f"/{slug or 'saas'}"}]):
		if action.get("url") not in existing_urls:
			actions.append(action)
	snapshot["actions"] = actions

	# Surface list emptiness as counts for UI clarity
	list_row_count = 0
	for group in (dashboard or {}).get("lists") or []:
		list_row_count += len(group.get("rows") or [])

	todos = []
	try:
		todos = frappe.get_all(
			"ToDo",
			filters={"allocated_to": user, "status": "Open"},
			fields=["name", "description", "date", "priority", "status"],
			order_by="modified desc",
			limit=12,
			ignore_permissions=True,
		)
	except Exception:
		todos = []

	notifications = []
	try:
		if frappe.db.exists("DocType", "Notification Log"):
			notifications = frappe.get_all(
				"Notification Log",
				filters={"for_user": user},
				fields=["name", "subject", "type", "read", "creation"],
				order_by="creation desc",
				limit=8,
				ignore_permissions=True,
			)
	except Exception:
		notifications = []

	full_name = frappe.db.get_value("User", user, "full_name") or user
	return {
		"authenticated": True,
		"user": user,
		"full_name": full_name,
		"user_type": frappe.db.get_value("User", user, "user_type") or "Website User",
		"vertical": vertical_id or slug,
		"sub_portal": requested_sub,
		"company": company_name,
		"branch": branch_name,
		"dashboard": dashboard,
		"snapshot": snapshot,
		"todos": todos,
		"notifications": notifications,
		"stats": {
			"cards": len((dashboard or {}).get("cards") or []),
			"list_groups": len((dashboard or {}).get("lists") or []),
			"list_rows": list_row_count,
			"catalog_items": len((snapshot or {}).get("items") or []),
			"open_todos": len(todos),
			"notifications": len(notifications),
			"actions": len((snapshot or {}).get("actions") or []),
		},
	}


@frappe.whitelist()
def get_portal_urls(company: str) -> dict:
	if not company:
		frappe.throw(_("Company is required"))
	if not frappe.has_permission("Experience Portal Hub", "read"):
		frappe.throw(_("Not permitted"), frappe.PermissionError)
	hub = frappe.db.get_value(
		"Experience Portal Hub",
		company,
		["site_slug", "default_branch"],
		as_dict=True,
	)
	slug = hub.site_slug if hub else None
	branch = hub.default_branch if hub else frappe.db.get_value("Branch", {"company": company}, "name")
	activity = get_company_business_activity(company)
	urls = build_portal_urls(company=company, site_slug=slug, branch=branch, activity=activity)
	public_url = urls.get("activity_site") or urls["home"]
	return {"company": company, "site_slug": slug, "public_url": public_url, "urls": urls}
