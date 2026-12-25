# Copyright (c) 2026, IBTools and contributors
# License: MIT-0. See LICENSE

"""What the IBTools pages share: the tools, the organization's own words, the brand and the menu."""

import copy
from pathlib import Path

import frappe
from frappe import _

ASSETS = "/assets/ibtools_website"
PUBLIC = Path(__file__).parent / "public"
MARK = f"{ASSETS}/images/ibtools-mark.svg"
# Link previews (og:image) need a bitmap, so pages name the PNG of the mark.
SOCIAL_IMAGE = f"{ASSETS}/images/ibtools-mark.png"
FALLBACK_ICON = MARK

# The badge each status wears (site.css .ibt-status-*).
STATUS_CLASS = {
	"Available": "available",
	"Preview": "preview",
	"In Development": "development",
	"Planned": "planned",
}

TOOL_FIELDS = [
	"name",
	"app_name",
	"slug",
	"category",
	"status",
	"display_order",
	"brand_color",
	"route",
	"icon",
	"logo",
	"tagline",
	"summary",
	"website_url",
	"documentation_url",
	"get_started_url",
	"source_url",
	"demo_url",
	"support_url",
	"chat_url",
	"chat_label",
	"contact_email",
]

THEME_MODE_SCRIPT = "<script>" + (Path(__file__).parent / "public/js/theme_mode.js").read_text() + "</script>"


# ---- Data for the pages ----------------------------------------------------------------------------


def get_tools():
	"""The published tools, in their display order, ready for a template."""
	tools = frappe.get_all(
		"IBTools App",
		filters={"published": 1},
		fields=TOOL_FIELDS,
		order_by="display_order asc, app_name asc",
	)
	return [decorate(tool) for tool in tools]


def decorate(tool):
	"""Add what a template needs to show a tool and leave the stored values alone."""
	tool = frappe._dict(tool)
	tool.url = f"/{tool.route}" if tool.route else f"/tools/{tool.slug or tool.name}"
	tool.icon_url = tool.icon or FALLBACK_ICON
	tool.logo_url = tool.logo or tool.icon_url
	tool.status_class = STATUS_CLASS.get(tool.status, "planned")
	tool.status_label = _(tool.status) if tool.status else ""
	tool.is_planned = tool.status == "Planned"
	return tool


def social_image(url):
	"""The image for a link preview: the PNG shipped beside a bundled SVG logo, since previews skip SVG."""
	if url and url.startswith(f"{ASSETS}/") and url.endswith(".svg"):
		png = url[: -len(".svg")] + ".png"
		if (PUBLIC / png[len(ASSETS) + 1 :]).exists():
			return png
	return url or SOCIAL_IMAGE


def get_settings():
	return frappe.get_cached_doc("IBTools Website Settings")


def get_resources(tool):
	"""The four ways into a tool that every tool page offers, whether or not each is ready yet."""
	support_url = (
		tool.support_url or tool.chat_url or (f"mailto:{tool.contact_email}" if tool.contact_email else "")
	)
	return [
		frappe._dict(
			key="docs",
			icon="book-open",
			label=_("Documentation"),
			url=tool.documentation_url,
			text=_("Guides and the user manual."),
			pending=_("The manual is still to be written."),
		),
		frappe._dict(
			key="demo",
			icon="monitor",
			label=_("Live demo"),
			url=tool.demo_url,
			text=_("Try it in your browser, with sample data."),
			pending=_("No public demo yet."),
		),
		frappe._dict(
			key="support",
			icon="life-buoy",
			label=_("Support"),
			url=support_url,
			text=_("Ask a question or report a problem."),
			pending=_("Write to us through the contact form."),
			fallback_url="/contact",
		),
		frappe._dict(
			key="source",
			icon="code",
			label=_("Source code"),
			url=tool.source_url,
			text=_("Free under MIT-0. Read it, run it, improve it."),
			pending=_("The code is not public yet."),
		),
	]


def get_screenshots(doc):
	"""The tool's screenshots, loaded from its own documentation so that a retaken one shows up by itself.

	Files are named the way churchit/docs/screenshots.py names them:
	<image name>-<desktop|mobile>-<light|dark>.webp.
	"""
	base = (doc.screenshots_url or "").rstrip("/")
	if not base:
		return []
	shots = []
	for row in doc.screenshots:
		devices = [
			frappe._dict(
				name=device,
				alt=alt.format(doc.app_name, row.title),
				images={
					theme: f"{base}/{row.image_name}-{device}-{theme}.webp" for theme in ("light", "dark")
				},
			)
			for device, alt in (
				("desktop", _("{0}: {1} on a computer")),
				("mobile", _("{0}: {1} on a phone")),
			)
			if row.get(device)
		]
		if devices:
			shots.append(frappe._dict(title=row.title, caption=row.caption, devices=devices))
	return shots


def get_app_page_context(doc):
	"""The context of a tool's page (/tools/<slug>), from its IBTools App record."""
	tool = decorate(doc.as_dict())
	tool.features = doc.features
	tool.shots = get_screenshots(doc)
	tool.install_options = doc.install_options
	tool.description = doc.description
	tool.audience = doc.audience
	tool.demo_username = doc.demo_username
	tool.demo_password = doc.demo_password
	tool.demo_note = doc.demo_note
	tool.support_note = doc.support_note
	return {
		"tool": tool,
		"resources": get_resources(tool),
		"other_tools": [t for t in get_tools() if t.name != doc.name],
		"settings": get_settings(),
		"title": doc.app_name,
		"body_class": "ibt-tool-page",
		"parents": [{"route": "tools", "title": _("Tools")}],
		"metatags": {
			"description": doc.summary or doc.tagline or frappe.utils.strip_html(doc.description or "")[:300],
			"image": social_image(tool.logo_url),
		},
	}


# ---- Every page -------------------------------------------------------------------------------------


def update_website_context(context):
	"""The brand in the navbar, the light/dark switch before first paint, and the Tools menu."""
	# Website Settings' name, not context.app_name: a tool's page puts its own app_name there.
	name = frappe.get_website_settings("app_name") or "IBTools"
	context["ibt_site_name"] = name
	if not context.get("brand_html"):
		context["brand_html"] = (
			f'<img class="ibt-brand-mark" src="{MARK}" alt="" width="28" height="28">'
			f'<span class="ibt-brand-name">{frappe.utils.escape_html(name)}</span>'
		)
	# head_html is the first thing in <head>, so the saved theme applies before the page paints.
	context["head_html"] = (context.get("head_html") or "") + THEME_MODE_SCRIPT
	context["body_class"] = ((context.get("body_class") or "") + " ibtools").strip()
	_add_tools_menu(context)


def _add_tools_menu(context):
	"""Give the navbar's Tools link a menu of the published tools, so a new tool shows up by itself.

	Only a Tools link (url /tools) that has no child links of its own gets one: a menu an editor
	built in Website Settings stays as they built it. Website Settings' rows are cached and
	shared, so the rows are copied before they change.
	"""
	items = context.get("top_bar_items") or []
	tools_link = next(
		(
			item
			for item in items
			if not item.get("parent_label") and (item.get("url") or "").rstrip("/") == "/tools"
		),
		None,
	)
	if not tools_link or tools_link.get("child_items"):
		return
	tools = get_tools()
	if not tools:
		return

	menu = copy.copy(tools_link)
	label = menu.get("label")
	menu.child_items = [
		frappe._dict(label=_("All tools"), url="/tools", parent_label=label),
		*(frappe._dict(label=tool.app_name, url=tool.url, parent_label=label) for tool in tools),
	]
	context["top_bar_items"] = [menu if item is tools_link else item for item in items]
