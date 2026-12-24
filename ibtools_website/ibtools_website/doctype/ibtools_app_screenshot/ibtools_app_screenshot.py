# Copyright (c) 2026, IBTools and contributors
# License: MIT-0. See LICENSE

from frappe.model.document import Document


class IBToolsAppScreenshot(Document):
	# begin: auto-generated types
	# This code is auto-generated. Do not modify anything in this block.

	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from frappe.types import DF

		caption: DF.SmallText | None
		desktop: DF.Check
		image_name: DF.Data
		mobile: DF.Check
		parent: DF.Data
		parentfield: DF.Data
		parenttype: DF.Data
		title: DF.Data
	# end: auto-generated types

	pass
