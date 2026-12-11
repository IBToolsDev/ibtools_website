# Copyright (c) 2026, IBTools and contributors
# License: MIT-0. See LICENSE

from frappe import _

from ibtools_website.website import SOCIAL_IMAGE, get_resources, get_settings, get_tools

sitemap = 1


def get_context(context):
	"""Where to get help with each tool, and how to reach IBTools itself."""
	tools = get_tools()
	for tool in tools:
		tool.resources = {resource.key: resource for resource in get_resources(tool)}
	context.tools = tools
	context.settings = get_settings()
	context.title = _("Support")
	context.no_breadcrumbs = True
	context.metatags = {
		"description": _("Documentation, demos, issue trackers and contacts for every IBTools tool."),
		"image": SOCIAL_IMAGE,
	}
	return context
