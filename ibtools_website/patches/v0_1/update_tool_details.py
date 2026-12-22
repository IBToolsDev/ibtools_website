# Copyright (c) 2026 IBTools.org
# License: MIT-0. See LICENSE

"""Bring Churchit, EvangelizeIT and MissionsIT up to date with what the apps do now, and spell the last
two the way the apps do. Only values still as first installed change: an edit stays, and a tool someone
deleted stays deleted. The new values are the starter content in data/tools.json and data/site.json."""

import json
from pathlib import Path

import frappe

from ibtools_website.install import _load

AS_INSTALLED = Path(__file__).parent / "tools_as_first_installed.json"
OLD_QUERY_OPTIONS = (
	"General question\nChurchit\nEvangelizeit\nCampit\nMissionsit\nAgencyit\nSchoolit\nBibleit\n"
	"I would like to help"
)


def execute():
	new_tools = {tool["slug"]: tool for tool in _load("tools.json")}
	for slug, old_values in json.loads(AS_INSTALLED.read_text()).items():
		if frappe.db.exists("IBTools App", slug):
			update_tool(frappe.get_doc("IBTools App", slug), old_values, new_tools[slug])
	update_contact_form()


def update_tool(doc, old_values, new_values):
	changed = False
	for field, old in old_values.items():
		if field == "features":
			current = [{"title": row.title, "description": row.description} for row in doc.features]
		else:
			current = doc.get(field) or ""
		if current == old:
			doc.set(field, new_values[field])
			changed = True
	if changed:
		doc.save(ignore_permissions=True)


def update_contact_form():
	settings = frappe.get_single("Contact Us Settings")
	if (settings.query_options or "").strip() == OLD_QUERY_OPTIONS:
		settings.query_options = _load("site.json")["contact_us_settings"]["query_options"]
		settings.save(ignore_permissions=True)
