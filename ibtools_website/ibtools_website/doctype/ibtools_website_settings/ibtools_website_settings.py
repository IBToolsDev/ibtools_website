# Copyright (c) 2026, IBTools and contributors
# License: MIT-0. See LICENSE

import frappe
from frappe.model.document import Document
from frappe.website.utils import clear_cache as clear_website_cache


class IBToolsWebsiteSettings(Document):
	"""The organization's own words: the home page, the vision, About Us and how to reach IBTools."""

	# begin: auto-generated types
	# This code is auto-generated. Do not modify anything in this block.

	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from frappe.types import DF

		from ibtools_website.ibtools_website.doctype.ibtools_principle.ibtools_principle import (
			IBToolsPrinciple,
		)

		about_content: DF.TextEditor | None
		chat_label: DF.Data | None
		chat_url: DF.Data | None
		contact_email: DF.Data | None
		donate_url: DF.Data | None
		github_url: DF.Data | None
		hero_label: DF.Data | None
		hero_text: DF.SmallText | None
		hero_title: DF.Data | None
		mission_statement: DF.SmallText | None
		principles: DF.Table[IBToolsPrinciple]
		scripture_reference: DF.Data | None
		scripture_text: DF.SmallText | None
		statement_of_faith: DF.TextEditor | None
		vision_intro: DF.SmallText | None
		vision_title: DF.Data | None
	# end: auto-generated types

	def on_update(self):
		# Every page shows some of these words, and Frappe caches pages for visitors.
		frappe.db.after_commit.add(clear_website_cache)
