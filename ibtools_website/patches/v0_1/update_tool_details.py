# Copyright (c) 2026 IBTools.org
# License: MIT-0. See LICENSE

"""Bring the pages of Churchit, Evangelizeit, Campit, Missionsit and Bibleit up to date with the apps and
their plans, and show Churchit's screenshots. Only values still as first installed change: an edit stays,
and a tool someone deleted stays deleted. The new values are the starter content in data/tools.json."""

import json
from pathlib import Path

import frappe

from ibtools_website.install import _load

AS_INSTALLED = Path(__file__).parent / "tools_as_first_installed.json"
TABLES = {
	"features": ("title", "description"),
	"screenshots": ("title", "image_name", "caption", "desktop", "mobile"),
}


def execute():
	new_tools = {tool["slug"]: tool for tool in _load("tools.json")}
	for slug, old_values in json.loads(AS_INSTALLED.read_text()).items():
		if frappe.db.exists("IBTools App", slug):
			update_tool(frappe.get_doc("IBTools App", slug), old_values, new_tools[slug])


def update_tool(doc, old_values, new_values):
	changed = False
	for field, old in old_values.items():
		if field in TABLES:
			current = [{key: row.get(key) for key in TABLES[field]} for row in doc.get(field)]
		else:
			current = doc.get(field) or ""
		if current == old:
			doc.set(field, new_values[field])
			changed = True
	if changed:
		doc.save(ignore_permissions=True)
