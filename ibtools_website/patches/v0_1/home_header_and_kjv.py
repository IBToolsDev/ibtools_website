# Copyright (c) 2026 IBTools.org
# License: MIT-0. See LICENSE

"""The home page shows one header instead of a kicker, a title and an introduction, and its verse is
the King James text, labelled KJV. Only values still as first installed change: an edit stays."""

import frappe

CHANGES = {
	"hero_label": ("Open-source software for ministry", ""),
	"hero_title": (
		"Tools for the work of the ministry, freely given.",
		"We build free and open-source tools for the ministry.",
	),
	"hero_text": (
		"IBTools builds free, open-source software for churches, evangelism, camps, missionaries, mission "
		"agencies, Christian schools and Bible study, so that ministries spend less on software and more of "
		"their time on people.",
		"",
	),
	"scripture_text": (
		"For the perfecting of the saints, for the work of the ministry, for the edifying of the body of Christ.",
		"For the perfecting of the saints, for the work of the ministry, for the edifying of the body of Christ:",
	),
	"scripture_reference": ("Ephesians 4:12", "Ephesians 4:12 (KJV)"),
}


def execute():
	settings = frappe.get_single("IBTools Website Settings")
	changed = False
	for field, (old, new) in CHANGES.items():
		if (settings.get(field) or "") == old:
			settings.set(field, new)
			changed = True
	if changed:
		settings.save(ignore_permissions=True)
