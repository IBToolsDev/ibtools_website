# Copyright (c) 2026, IBTools and contributors
# License: MIT-0. See LICENSE

import frappe
from frappe import _

from ibtools_website.website import SOCIAL_IMAGE, get_settings, get_tools

sitemap = 1


def get_context(context):
	"""The home page: the vision of IBTools and the suite of tools, with the turntable of every tool."""
	settings = get_settings()
	context.settings = settings
	context.tools = get_tools()
	context.title = _("IBTools: open-source tools for ministry")
	context.full_width = True
	context.no_breadcrumbs = True
	context.metatags = {
		"description": settings.hero_text or settings.hero_title or "",
		"image": SOCIAL_IMAGE,
	}
	return context
