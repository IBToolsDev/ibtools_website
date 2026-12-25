# Copyright (c) 2026, IBTools and contributors
# License: MIT-0. See LICENSE

import json

import frappe
from frappe.tests import IntegrationTestCase

from ibtools_website.install import _load, add_starter_content
from ibtools_website.patches.v0_1 import churchit_install_options, tools_stand_alone, update_tool_details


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
		if field in update_tool_details.TABLES:
			keys = update_tool_details.TABLES[field]
			value = [{key: row.get(key) for key in keys} for row in value]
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
		self.assert_is_new("missionsit", "audience")

	def test_a_deleted_tool_stays_deleted(self):
		frappe.delete_doc("IBTools App", "evangelizeit", force=True)
		update_tool_details.execute()
		self.assertFalse(frappe.db.exists("IBTools App", "evangelizeit"))


class TestToolsStandAlone(IntegrationTestCase):
	def test_only_the_first_installed_sentence_changes(self):
		settings = frappe.get_single("IBTools Website Settings")
		settings.set("principles", [])
		settings.append("principles", {"title": "One family", "description": tools_stand_alone.OLD})
		settings.append("principles", {"title": "Edited", "description": "Edited by a person"})
		settings.save()
		self.addCleanup(frappe.db.rollback)

		tools_stand_alone.execute()

		settings.reload()
		self.assertEqual(
			[row.description for row in settings.principles], [tools_stand_alone.NEW, "Edited by a person"]
		)

	def test_a_new_site_starts_with_the_new_sentence(self):
		descriptions = [row["description"] for row in _load("site.json")["settings"]["principles"]]
		self.assertIn(tools_stand_alone.NEW, descriptions)


class TestChurchitInstallOptions(IntegrationTestCase):
	def set_up_churchit(self, options, url):
		doc = frappe.get_doc("IBTools App", "churchit")
		doc.set("install_options", options)
		doc.get_started_url = url
		doc.save()
		churchit_install_options.execute()
		return doc.reload()

	def test_the_three_ways_are_added(self):
		doc = self.set_up_churchit([], churchit_install_options.OLD_URL)
		self.assertEqual(len(doc.install_options), 3)
		self.assertEqual(doc.get_started_url, "https://churchit.app/getting-started.html")

	def test_an_edited_address_stays(self):
		doc = self.set_up_churchit([], "https://example.com/start")
		self.assertEqual(len(doc.install_options), 3)
		self.assertEqual(doc.get_started_url, "https://example.com/start")

	def test_ways_an_editor_added_stay(self):
		own = {"title": "Own way", "url": "https://example.com/own"}
		doc = self.set_up_churchit([own], churchit_install_options.OLD_URL)
		self.assertEqual([row.title for row in doc.install_options], ["Own way"])
