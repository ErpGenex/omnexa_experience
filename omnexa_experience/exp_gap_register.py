# Copyright (c) 2026, Omnexa and contributors
# License: MIT
"""omnexa_experience gap register — 48 items vs global platform leader."""

from __future__ import annotations
import os
import frappe
from frappe.utils import get_bench_path

GLOBAL_LEADER_TARGET = 4.85
GAPS_TOTAL = 17
APP = "omnexa_experience"

GAP_DEFINITIONS: list[dict] = [
	{"id": "EX-001", "domain": "integration", "title": "Global benchmark module", "wave": 1, "detect": "module:exp_global_benchmark"},
	{"id": "EX-002", "domain": "integration", "title": "Gap register", "wave": 1, "detect": "module:exp_gap_register"},
	{"id": "EX-003", "domain": "integration", "title": "App hooks registered", "wave": 1, "detect": "file:hooks.py"},
	{"id": "EX-004", "domain": "integration", "title": "Assessment export", "wave": 1, "detect": "module:exp_assessment"},
	{"id": "EX-005", "domain": "portfolio", "title": "Web Order", "wave": 1, "detect": "doctype:Web Order"},
	{"id": "EX-006", "domain": "portfolio", "title": "Experience Booking", "wave": 1, "detect": "doctype:Booking"},
	{"id": "EX-007", "domain": "portfolio", "title": "Experience Tenant Theme", "wave": 1, "detect": "doctype:Experience Tenant Theme"},
	{"id": "EX-008", "domain": "portfolio", "title": "Catalog Item", "wave": 1, "detect": "doctype:Catalog Item"},
	{"id": "EX-009", "domain": "analytics", "title": "Sector analytics API", "wave": 2, "detect": "api:omnexa_experience.exp_global_extensions.compute_sector_analytics"},
	{"id": "EX-010", "domain": "analytics", "title": "Demand forecast API", "wave": 2, "detect": "api:omnexa_experience.exp_global_extensions.forecast_demand_pipeline"},
	{"id": "EX-011", "domain": "analytics", "title": "Executive dashboard API", "wave": 2, "detect": "api:omnexa_experience.vertical_dashboard_api.get_vertical_dashboard"},
	{"id": "EX-012", "domain": "digital", "title": "Executive dashboard page fixture", "wave": 2, "detect": "file:omnexa_experience/page/exp_executive_dashboard/exp_executive_dashboard.json"},
	{"id": "EX-013", "domain": "digital", "title": "Guest catalog API", "wave": 2, "detect": "api:omnexa_experience.omnexa_experience.guest_catalog.list_published_catalog_items"},
	{"id": "EX-014", "domain": "digital", "title": "Portal /me bearer API", "wave": 2, "detect": "api:omnexa_experience.omnexa_experience.portal_me.list_my_web_orders"},
	{"id": "EX-015", "domain": "digital", "title": "Theme publish API", "wave": 2, "detect": "api:omnexa_experience.omnexa_experience.doctype.experience_tenant_theme.experience_tenant_theme.publish_theme"},
	{"id": "EX-016", "domain": "compliance", "title": "SAP parity test", "wave": 1, "detect": "file:tests/test_sap_parity_sector.py"},
	{"id": "EX-017", "domain": "compliance", "title": "Public portal test suite", "wave": 1, "detect": "file:tests/test_public_portal.py"},
]

def _detect_gap(gap: dict) -> bool:
	detect = gap.get("detect")
	if not detect:
		return False
	try:
		if detect.startswith("doctype:"):
			return bool(frappe.db.exists("DocType", detect.split(":", 1)[1]))
		if detect.startswith("page:"):
			return bool(frappe.db.exists("Page", detect.split(":", 1)[1]))
		if detect.startswith("report:"):
			return bool(frappe.db.exists("Report", detect.split(":", 1)[1]))
		if detect.startswith("api:"):
			return bool(frappe.get_attr(detect.split(":", 1)[1]))
		if detect.startswith("module:"):
			target = detect.split(":", 1)[1]
			if "." in target and not target.startswith(APP):
				return bool(frappe.get_module(target))
			return bool(frappe.get_module(f"{APP}.{target}"))
		if detect.startswith("file:"):
			rel = detect.split(":", 1)[1]
			root = os.path.join(get_bench_path(), "apps", APP, APP)
			return os.path.isfile(os.path.join(root, rel))
	except Exception:
		return False
	return False

def get_gap_status() -> dict:
	rows, closed = [], 0
	for gap in GAP_DEFINITIONS:
		ok = _detect_gap(gap)
		if ok:
			closed += 1
		rows.append({**gap, "status": "closed" if ok else "open"
	})
	return {
		"version": "2026.06.13", "target_score": GLOBAL_LEADER_TARGET,
		"gaps_total": GAPS_TOTAL, "gaps_closed": closed, "gaps_open": GAPS_TOTAL - closed,
		"global_leader_gate": closed >= GAPS_TOTAL, "gaps": rows
	}
