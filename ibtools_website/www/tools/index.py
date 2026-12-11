# Copyright (c) 2026, IBTools and contributors
# License: MIT-0. See LICENSE

from frappe import _

from ibtools_website.website import SOCIAL_IMAGE, get_resources, get_tools

sitemap = 1


def get_context(context):
	"""Every tool in the suite, each with its way into the documentation, the demo and support."""
	tools = get_tools()
	for tool in tools:
		tool.resources = get_resources(tool)
	context.tools = tools
	context.title = _("Tools")
	context.no_breadcrumbs = True
	context.metatags = {
		"description": _(
			"The IBTools suite: free, open-source tools for churches, evangelism, camps, missionaries, mission agencies, schools and Bible study."
		),
		"image": SOCIAL_IMAGE,
	}
	return context
