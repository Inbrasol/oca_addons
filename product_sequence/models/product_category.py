# Copyright 2018 ForgeFlow S.L.
#   (http://www.forgeflow.com)
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import api, fields, models


class ProductCategory(models.Model):
    _inherit = "product.category"

    code_prefix = fields.Char(
        string="Prefix for Product Internal Reference",
        help="Prefix used to generate the internal reference for products "
        "created with this category. If blank the "
        "default sequence will be used.",
    )
    sequence_id = fields.Many2one(
        comodel_name="ir.sequence",
        string="Product Sequence",
        help="Sequence used to generate the internal reference for products "
        "created with this category. You can select an existing sequence "
        "to share it across multiple categories, or set a prefix to "
        "auto-create a dedicated one.",
        copy=False,
    )

    @api.model
    def _prepare_ir_sequence(self, prefix):
        """Prepare the vals for creating the sequence
        :param prefix: a string with the prefix of the sequence.
        :return: a dict with the values.
        """
        vals = {
            "name": "Product " + prefix,
            "code": "product.product - " + prefix,
            "padding": 5,
            "prefix": prefix,
            "company_id": False,
        }
        return vals

    def write(self, vals):
        prefix = vals.get("code_prefix", False)
        # Only auto-manage sequence from prefix when no sequence is explicitly set
        if prefix and "sequence_id" not in vals:
            for rec in self:
                if rec.sequence_id:
                    rec.sudo().sequence_id.prefix = prefix
                else:
                    seq_vals = self._prepare_ir_sequence(prefix)
                    rec.sequence_id = self.env["ir.sequence"].create(seq_vals)
        return super().write(vals)

    @api.model_create_multi
    def create(self, vals_list):
        vals_list_updated = []
        for vals in vals_list:
            prefix = vals.get("code_prefix", False)
            # Only auto-create sequence from prefix when no sequence is explicitly provided
            if prefix and not vals.get("sequence_id"):
                seq_vals = self._prepare_ir_sequence(prefix)
                sequence = self.env["ir.sequence"].create(seq_vals)
                vals_list_updated.append(dict(vals, sequence_id=sequence.id))
            else:
                vals_list_updated.append(vals)
        return super().create(vals_list_updated)
