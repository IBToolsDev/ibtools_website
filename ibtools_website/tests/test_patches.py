# Copyright (c) 2026, IBTools and contributors
# License: MIT-0. See LICENSE

import json

import frappe
from frappe.tests import IntegrationTestCase

from ibtools_website.install import _load, add_starter_content
from ibtools_website.patches.v0_1 import update_tool_details


class TestUpdateToolDetails(IntegrationTestCase):
	def setUp(self):
		add_starter_content()
		self.old = json.loads(update_tool_details.AS_INSTALLED.read_text())
		self.new = {tool["slug"]: tool for tool in _load("tools.json")}
		for slug, values in self.old.items():
			doc = frappe.get_doc("IBTools App", slug)
			doc.update(values)
			doc.save()
		self.addCleanup(frappe.db.rollback)

	def assert_is_new(self, slug, field):
		value = frappe.get_doc("IBTools App", slug).get(field)
		if field == "features":
			value = [{"title": row.title, "description": row.description} for row in value]
		self.assertEqual(value, self.new[slug][field], f"{slug}: {field}")

	def test_untouched_tools_are_brought_up_to_date(self):
		update_tool_details.execute()
		for slug, values in self.old.items():
			for field in values:
				self.assert_is_new(slug, field)

	def test_an_edit_stays_and_the_rest_is_updated(self):
		doc = frappe.get_doc("IBTools App", "missionsit")
		doc.summary = "Edited by a person"
		doc.features[0].description = "Edited by a person"
		doc.save()
		update_tool_details.execute()
		doc.reload()
		self.assertEqual(doc.summary, "Edited by a person")
		self.assertEqual(doc.features[0].description, "Edited by a person")
		self.assertEqual(len(doc.features), len(self.old["missionsit"]["features"]))
		self.assert_is_new("missionsit", "app_name")

	def test_a_deleted_tool_stays_deleted(self):
		frappe.delete_doc("IBTools App", "evangelizeit", force=True)
		update_tool_details.execute()
		self.assertFalse(frappe.db.exists("IBTools App", "evangelizeit"))

	def test_the_contact_form_uses_the_new_names(self):
		settings = frappe.get_single("Contact Us Settings")
		settings.query_options = update_tool_details.OLD_QUERY_OPTIONS
		settings.save()
		update_tool_details.execute()
		self.assertIn("EvangelizeIT", frappe.get_single("Contact Us Settings").query_options)
