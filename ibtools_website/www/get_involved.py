# Copyright (c) 2026, IBTools and contributors
# License: MIT-0. See LICENSE

from frappe import _

from ibtools_website.website import SOCIAL_IMAGE, get_settings, get_tools

sitemap = 1


def get_context(context):
	"""How to help: pray, build, test, translate, write, and tell us what a ministry needs."""
	settings = get_settings()
	context.settings = settings
	context.tools = [tool for tool in get_tools() if tool.source_url]
	context.title = _("Get Involved")
	context.no_breadcrumbs = True
	context.metatags = {
		"description": _(
			"IBTools is built by volunteers. Pray, write code, test, translate or write documentation for free, open-source ministry software."
		),
		"image": SOCIAL_IMAGE,
	}
	return context
