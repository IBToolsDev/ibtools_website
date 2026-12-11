# Copyright (c) 2026, IBTools and contributors
# License: MIT-0. See LICENSE

"""Starter content for a new IBTools website.

The seven tools, the home page and About copy, the navbar, the footer and the contact form are
added once, when the app is installed. After that they belong to the site's editors: a migrate
never puts back a tool someone deleted or a sentence someone rewrote.

To add any piece that is missing again (an empty field is filled, a deleted tool comes back, an
edited one is left as it is):

    bench --site <site> execute ibtools_website.install.add_starter_content
"""

import json
from pathlib import Path

import frappe

DATA = Path(__file__).parent / "data"
DONE_KEY = "ibtools_website_starter_content"


def after_install():
	add_starter_content()


def after_migrate():
	# A site that had the app before the starter content existed gets it once.
	if not frappe.db.get_default(DONE_KEY):
		add_starter_content()


def add_starter_content():
	site = _load("site.json")
	add_tools(_load("tools.json"))
	add_settings(site["settings"])
	add_website_settings(site)
	add_contact_us_settings(site["contact_us_settings"])
	frappe.db.set_default(DONE_KEY, "1")


def add_tools(tools):
	for tool in tools:
		if not frappe.db.exists("IBTools App", tool["slug"]):
			frappe.get_doc({"doctype": "IBTools App", "published": 1, **tool}).insert(ignore_permissions=True)
			continue
		# A tool that is already there keeps every value an editor gave it; only empty fields are filled.
		doc = frappe.get_doc("IBTools App", tool["slug"])
		changed = False
		for key, value in tool.items():
			if key == "features":
				if not doc.features:
					for row in value:
						doc.append("features", row)
					changed = True
			elif not doc.get(key):
				doc.set(key, value)
				changed = True
		if changed:
			doc.save(ignore_permissions=True)


def add_settings(values):
	settings = frappe.get_single("IBTools Website Settings")
	for key, value in values.items():
		if key == "principles":
			if not settings.principles:
				for row in value:
					settings.append("principles", row)
		elif not settings.get(key):
			settings.set(key, value)
	settings.save(ignore_permissions=True)


def add_website_settings(site):
	settings = frappe.get_single("Website Settings")
	if not settings.top_bar_items:
		for row in site["top_bar_items"]:
			settings.append("top_bar_items", row)
	if not settings.footer_items:
		for row in site["footer_items"]:
			settings.append("footer_items", row)
	for key, value in site["website_settings"].items():
		# A new site's Website Settings already says "Frappe" as its name: that is a default, not a choice.
		if not settings.get(key) or (key == "app_name" and settings.get(key) == "Frappe"):
			settings.set(key, value)
	settings.save(ignore_permissions=True)


def add_contact_us_settings(values):
	"""Turn on Frappe's contact form at /contact, which every IBTools page links to. Messages arrive
	in the desk as Communications, and by email too once Forward To Email is set."""
	settings = frappe.get_single("Contact Us Settings")
	settings.is_disabled = 0
	for key, value in values.items():
		if not settings.get(key):
			settings.set(key, value)
	settings.save(ignore_permissions=True)


def _load(name):
	return json.loads((DATA / name).read_text())
