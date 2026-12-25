# Copyright (c) 2026, IBTools and contributors
# License: MIT-0. See LICENSE

import frappe
from frappe.tests import IntegrationTestCase
from frappe.website.serve import get_response_content

from ibtools_website.website import get_tools


class TestIBToolsApp(IntegrationTestCase):
	def make_tool(self, **values):
		doc = frappe.get_doc(
			{
				"doctype": "IBTools App",
				"app_name": "Test Toolit",
				"category": "Testing",
				"status": "Planned",
				"display_order": 999,
				"published": 1,
				**values,
			}
		).insert()
		self.addCleanup(frappe.delete_doc, "IBTools App", doc.name, force=True)
		return doc

	def test_slug_and_route_come_from_the_name(self):
		doc = self.make_tool(app_name="Test Toolit Plus")
		self.assertEqual(doc.name, "test-toolit-plus")
		self.assertEqual(doc.slug, "test-toolit-plus")
		self.assertEqual(doc.route, "tools/test-toolit-plus")

	def test_a_bad_slug_is_refused(self):
		with self.assertRaises(frappe.ValidationError):
			self.make_tool(slug="Not A Slug")

	def test_only_published_tools_are_listed_in_order(self):
		first = self.make_tool(app_name="Test Toolit A", display_order=998)
		hidden = self.make_tool(app_name="Test Toolit B", published=0)
		names = [tool.name for tool in get_tools()]
		self.assertIn(first.name, names)
		self.assertNotIn(hidden.name, names)
		self.assertEqual(names[-1], first.name)

	def test_the_tool_page_shows_its_links_and_credentials(self):
		doc = self.make_tool(
			app_name="Test Toolit Demo",
			documentation_url="https://docs.example.com/manual",
			demo_url="https://demo.example.com",
			demo_username="demo@example.com",
			demo_password="Demo-Only-1",
			support_url="https://github.com/example/toolit/issues",
		)
		html = get_response_content(f"/{doc.route}")
		self.assertIn("Test Toolit Demo", html)
		self.assertIn("https://docs.example.com/manual", html)
		self.assertIn("https://demo.example.com", html)
		self.assertIn("demo@example.com", html)
		self.assertIn("Demo-Only-1", html)
		self.assertIn("https://github.com/example/toolit/issues", html)

	def test_an_unpublished_tool_has_no_page(self):
		doc = self.make_tool(app_name="Test Toolit Hidden", published=0)
		html = get_response_content(f"/{doc.route}", http_status_code=404)
		self.assertNotIn("Test Toolit Hidden", html)

	def test_screenshots_load_from_the_documentation(self):
		base = "https://docs.example.com/screenshots"
		row = {"title": "Home", "image_name": "home", "desktop": 1, "mobile": 0}
		doc = self.make_tool(app_name="Test Toolit Shots", screenshots_url=f"{base}/", screenshots=[row])
		html = get_response_content(f"/{doc.route}")
		self.assertIn(f'src="{base}/home-desktop-light.webp"', html)
		self.assertIn(f'src="{base}/home-desktop-dark.webp"', html)
		self.assertNotIn("home-mobile", html)

	def test_a_tool_without_screenshots_has_no_screenshots_section(self):
		doc = self.make_tool(app_name="Test Toolit No Shots")
		self.assertNotIn("screenshots-heading", get_response_content(f"/{doc.route}"))

	def test_get_started_shows_every_way_to_install(self):
		doc = self.make_tool(
			app_name="Test Toolit Install",
			get_started_url="https://docs.example.com/install",
			install_options=[
				{"title": "Hosted", "url": "https://cloud.example.com/toolit", "cost": "A few dollars"},
				{"title": "Own server", "url": "https://docs.example.com/docker", "recommended": 1},
			],
		)
		html = get_response_content(f"/{doc.route}")
		self.assertIn('href="#get-started"', html)
		for text in ("https://cloud.example.com/toolit", "https://docs.example.com/docker", "A few dollars"):
			self.assertIn(text, html)
		self.assertEqual(html.count("Recommended"), 1)
		self.assertIn("https://docs.example.com/install", html)

	def test_a_tool_with_only_an_address_links_straight_to_it(self):
		doc = self.make_tool(app_name="Test Toolit Link", get_started_url="https://docs.example.com/install")
		html = get_response_content(f"/{doc.route}")
		self.assertIn("https://docs.example.com/install", html)
		self.assertNotIn("get-started-heading", html)
