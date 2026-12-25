# Copyright (c) 2026, IBTools and contributors
# License: MIT-0. See LICENSE

from frappe.model.document import Document


class IBToolsAppInstallOption(Document):
	# begin: auto-generated types
	# This code is auto-generated. Do not modify anything in this block.

	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from frappe.types import DF

		best_for: DF.SmallText | None
		cost: DF.Data | None
		effort: DF.Data | None
		parent: DF.Data
		parentfield: DF.Data
		parenttype: DF.Data
		recommended: DF.Check
		title: DF.Data
		url: DF.Data
	# end: auto-generated types

	pass
