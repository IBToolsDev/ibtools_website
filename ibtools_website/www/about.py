# Copyright (c) 2026, IBTools and contributors
# License: MIT-0. See LICENSE

from frappe import _

from ibtools_website.website import SOCIAL_IMAGE, get_settings, get_tools

sitemap = 1


def get_context(context):
	"""About IBTools. Takes the place of Frappe's About Us page; the words are in IBTools Website Settings."""
	settings = get_settings()
	context.settings = settings
	context.tools = get_tools()
	context.title = _("About IBTools")
	context.no_breadcrumbs = True
	context.metatags = {
		"description": settings.mission_statement or settings.hero_text or settings.hero_title or "",
		"image": SOCIAL_IMAGE,
	}
	return context
