# Copyright 2026 INBRASOL
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
from odoo import fields, models


class ProductTemplate(models.Model):
    _inherit = "product.template"

    uom_pricelist_item_ids = fields.One2many(
        "product.pricelist.item",
        "product_tmpl_id",
        string="Precios por unidad de medida",
        domain=[("product_uom_id", "!=", False)],
        help="Items de lista de precios con una unidad de medida específica "
        "(Docena, Caja, ...). Se editan aquí o desde la carga masiva y se "
        "ofrecen como precio por UdM en el Punto de Venta.",
    )
