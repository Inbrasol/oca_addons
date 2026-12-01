# Copyright 2022 ForgeFlow S.L.
#   (http://www.forgeflow.com)
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).

from odoo import api, fields, models


class PurchaseOrder(models.Model):
    _inherit = "purchase.order"

    tag_ids = fields.Many2many(
        comodel_name="purchase.tag",
        relation="purchase_order_tag_rel",
        column1="purchase_order_id",
        column2="tag_id",
        string="Related Tags",
    )

    tag_id = fields.Many2one(
        comodel_name="purchase.tag",
        string="Main Tag",
        store=True,
    )

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        for record in records:
            if not record.tag_id:
                # sudo: la etiqueta principal nace con la OC. Sin él, Compras/usuario
                # no puede crear ninguna OC (purchase.tag solo da create al administrador).
                tag = self.env["purchase.tag"].sudo().create({"name": record.name})
                record.tag_id = tag.id
        return records
