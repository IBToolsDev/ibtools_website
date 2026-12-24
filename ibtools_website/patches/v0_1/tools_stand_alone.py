# Copyright (c) 2026 IBTools.org
# License: MIT-0. See LICENSE

"""The home and About pages say that each tool is complete on its own, no longer that the tools share a core.
Only the sentence as first installed changes: an edit stays."""

import frappe

OLD = (
	"The tools are being built on a shared core, so that a person, a church or a missionary is the same "
	"record in every tool a ministry installs."
)
NEW = (
	"Each tool is complete on its own. A ministry that uses more than one can connect them, and chooses "
	"what they share."
)


def execute():
	settings = frappe.get_single("IBTools Website Settings")
	rows = [row for row in settings.principles if row.description == OLD]
	for row in rows:
		row.description = NEW
	if rows:
		settings.save(ignore_permissions=True)
