# Copyright (c) 2026 IBTools.org
# License: MIT-0. See LICENSE

"""Show the ways to install Churchit under Get Started on its page. Ways an editor already added stay, and
the Get Started address changes only if it is still the one first installed."""

import frappe

from ibtools_website.install import _load

OLD_URL = "https://frappecloud.com/marketplace/apps/churchit"


def execute():
	if not frappe.db.exists("IBTools App", "churchit"):
		return
	doc = frappe.get_doc("IBTools App", "churchit")
	if doc.install_options:
		return
	new = next(tool for tool in _load("tools.json") if tool["slug"] == "churchit")
	doc.set("install_options", new["install_options"])
	if doc.get_started_url == OLD_URL:
		doc.get_started_url = new["get_started_url"]
	doc.save(ignore_permissions=True)
