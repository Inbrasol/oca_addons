# Copyright 2022 ForgeFlow S.L.
#   (http://www.forgeflow.com)
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).

from random import randint

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class PurchaseTag(models.Model):
    _name = "purchase.tag"
    _description = "Purchase Tag"
    _parent_store = True
    _rec_name = "name"

    def _get_default_color(self):
        return randint(1, 11)

    name = fields.Char("Tag Name", required=True, translate=True)
    color = fields.Integer(default=lambda self: self._get_default_color())
    parent_id = fields.Many2one("purchase.tag", index=True, ondelete="cascade")
    child_ids = fields.One2many("purchase.tag", "parent_id")
    parent_path = fields.Char(index=True, unaccent=False)

    # Odoo 19: models.Constraint reemplaza _sql_constraints
    _tag_name_uniq = models.Constraint(
        "unique (name)",
        "Tag name already exists !",
    )

    # Odoo 19: name_get() -> _compute_display_name()
    @api.depends("name", "parent_id.display_name")
    def _compute_display_name(self):
        for tag in self:
            names = []
            current = tag
            while current:
                names.append(current.name or "")
                current = current.parent_id
            tag.display_name = " / ".join(reversed(names))

    # Odoo 19: name_search() -> _search_display_name()
    @api.model
    def _search_display_name(self, operator, value):
        if value and isinstance(value, str):
            value = value.split(" / ")[-1]
        return [("name", operator, value)]

    @api.constrains("parent_id")
    def _check_parent_recursion(self):
        if self._has_cycle("parent_id"):
            raise ValidationError(_("Tags cannot be recursive."))
