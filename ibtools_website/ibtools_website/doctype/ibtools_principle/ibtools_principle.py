# Copyright (c) 2026, IBTools and contributors
# License: MIT-0. See LICENSE

from frappe.model.document import Document


class IBToolsPrinciple(Document):
	# begin: auto-generated types
	# This code is auto-generated. Do not modify anything in this block.

	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from frappe.types import DF

		description: DF.SmallText | None
		parent: DF.Data
		parentfield: DF.Data
		parenttype: DF.Data
		scripture: DF.Data | None
		title: DF.Data
	# end: auto-generated types

	pass
