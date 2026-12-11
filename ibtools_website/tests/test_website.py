# Copyright (c) 2026, IBTools and contributors
# License: MIT-0. See LICENSE

import frappe
from frappe.tests import IntegrationTestCase
from frappe.website.serve import get_response_content

from ibtools_website.install import add_starter_content
from ibtools_website.website import get_tools, update_website_context

PAGES = ("/", "/about", "/tools", "/get-involved", "/support")


class TestWebsite(IntegrationTestCase):
	@classmethod
	def setUpClass(cls):
		super().setUpClass()
		add_starter_content()

	def test_every_page_renders(self):
		for path in PAGES:
			with self.subTest(path=path):
				html = get_response_content(path)
				self.assertIn("ibt-brand-name", html, path)
				self.assertIn("/assets/ibtools_website/css/site.css", html, path)

	def test_the_home_page_has_the_vision_and_the_turntable(self):
		html = get_response_content("/")
		settings = frappe.get_single("IBTools Website Settings")
		self.assertIn(settings.hero_title, html)
		self.assertIn("data-turntable", html)
		for tool in get_tools():
			self.assertIn(f'data-url="{tool.url}"', html)

	def test_the_tools_page_lists_every_tool(self):
		html = get_response_content("/tools")
		for tool in get_tools():
			self.assertIn(tool.url, html)

	def test_the_tools_menu_lists_every_tool(self):
		context = frappe._dict(
			top_bar_items=[frappe._dict(label="Tools", url="/tools", child_items=[])],
		)
		update_website_context(context)
		menu = context.top_bar_items[0]
		self.assertEqual(menu.child_items[0].url, "/tools")
		self.assertEqual([item.url for item in menu.child_items[1:]], [tool.url for tool in get_tools()])

	def test_a_menu_an_editor_built_is_left_alone(self):
		own = frappe._dict(label="Churchit only", url="/tools/churchit", parent_label="Tools")
		context = frappe._dict(top_bar_items=[frappe._dict(label="Tools", url="/tools", child_items=[own])])
		update_website_context(context)
		self.assertEqual(context.top_bar_items[0].child_items, [own])

	def test_starter_content_never_overwrites_an_edit(self):
		before = frappe.db.get_value("IBTools App", "churchit", "tagline")
		self.addCleanup(frappe.db.set_value, "IBTools App", "churchit", "tagline", before)
		frappe.db.set_value("IBTools App", "churchit", "tagline", "Edited by a person")
		add_starter_content()
		self.assertEqual(frappe.db.get_value("IBTools App", "churchit", "tagline"), "Edited by a person")
		self.assertEqual(frappe.db.count("IBTools App", {"name": "churchit"}), 1)

	def test_starter_content_fills_an_empty_field(self):
		before = frappe.db.get_value("IBTools App", "campit", "summary")
		self.addCleanup(frappe.db.set_value, "IBTools App", "campit", "summary", before)
		frappe.db.set_value("IBTools App", "campit", "summary", "")
		add_starter_content()
		self.assertEqual(frappe.db.get_value("IBTools App", "campit", "summary"), before)
