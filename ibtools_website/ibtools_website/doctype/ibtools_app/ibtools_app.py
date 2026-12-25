# Copyright (c) 2026, IBTools and contributors
# License: MIT-0. See LICENSE

import re

import frappe
from frappe import _
from frappe.website.utils import clear_cache as clear_website_cache
from frappe.website.website_generator import WebsiteGenerator

ROUTE_PREFIX = "tools"
SLUG_PATTERN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


class IBToolsApp(WebsiteGenerator):
	"""One tool in the IBTools suite, with its own page at /tools/<slug>.

	The slug is the record's name, so a tool keeps its address for good once
	it is saved: links to /tools/churchit from other sites never break.
	"""

	# begin: auto-generated types
	# This code is auto-generated. Do not modify anything in this block.

	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from frappe.types import DF

		from ibtools_website.ibtools_website.doctype.ibtools_app_feature.ibtools_app_feature import (
			IBToolsAppFeature,
		)
		from ibtools_website.ibtools_website.doctype.ibtools_app_install_option.ibtools_app_install_option import (
			IBToolsAppInstallOption,
		)
		from ibtools_website.ibtools_website.doctype.ibtools_app_screenshot.ibtools_app_screenshot import (
			IBToolsAppScreenshot,
		)

		app_name: DF.Data
		audience: DF.SmallText | None
		brand_color: DF.Color | None
		category: DF.Data | None
		chat_label: DF.Data | None
		chat_url: DF.Data | None
		contact_email: DF.Data | None
		demo_note: DF.SmallText | None
		demo_password: DF.Data | None
		demo_url: DF.Data | None
		demo_username: DF.Data | None
		description: DF.TextEditor | None
		display_order: DF.Int
		documentation_url: DF.Data | None
		features: DF.Table[IBToolsAppFeature]
		get_started_url: DF.Data | None
		icon: DF.AttachImage | None
		install_options: DF.Table[IBToolsAppInstallOption]
		logo: DF.AttachImage | None
		published: DF.Check
		route: DF.Data | None
		screenshots: DF.Table[IBToolsAppScreenshot]
		screenshots_url: DF.Data | None
		slug: DF.Data | None
		source_url: DF.Data | None
		status: DF.Literal["Available", "Preview", "In Development", "Planned"]
		summary: DF.SmallText | None
		support_note: DF.SmallText | None
		support_url: DF.Data | None
		tagline: DF.Data | None
		website_url: DF.Data | None
	# end: auto-generated types

	website = frappe._dict(page_title_field="app_name")

	def autoname(self):
		self.set_slug()
		self.name = self.slug

	def validate(self):
		self.set_slug()
		self.route = f"{ROUTE_PREFIX}/{self.slug}"

	def set_slug(self):
		if not self.slug:
			self.slug = self.scrub(self.app_name or "")
		self.slug = self.slug.strip().lower()
		if not SLUG_PATTERN.match(self.slug):
			frappe.throw(
				_("The slug may use only lowercase letters, digits and single hyphens, such as {0}.").format(
					"<code>churchit</code>"
				),
				title=_("Invalid Slug"),
			)

	def clear_cache(self):
		# The home page, the Tools page, the Support page and the menu list every tool.
		super().clear_cache()
		frappe.db.after_commit.add(clear_website_cache)

	def get_context(self, context):
		from ibtools_website.website import get_app_page_context

		context.update(get_app_page_context(self))
