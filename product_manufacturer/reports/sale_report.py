# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl.html)

from odoo import fields, models


class SaleReport(models.Model):
    _inherit = "sale.report"

    manufacturer_id = fields.Many2one(
        comodel_name="res.partner",
        string="Fabricante",
    )
    holder_id = fields.Many2one(
        comodel_name="res.partner",
        string="Titular",
    )
    manufacturer_category_id = fields.Many2one(
        comodel_name="manufacturer.product.category",
        string="Categoría de Fabricante",
    )
    manufacturer_classification_id = fields.Many2one(
        comodel_name="manufacturer.product.classification",
        string="Clasificación de Producto del Fabricante",
    )

    def _select_additional_fields(self):
        res = super()._select_additional_fields()
        res["manufacturer_id"] = "t.manufacturer_id"
        res["holder_id"] = "t.holder_id"
        res["manufacturer_category_id"] = "t.manufacturer_category_id"
        res["manufacturer_classification_id"] = "t.manufacturer_classification_id"
        return res

    def _group_by_sale(self):
        group_by = super()._group_by_sale()
        group_by = f"""
            {group_by},
            t.manufacturer_id,
            t.holder_id,
            t.manufacturer_category_id,
            t.manufacturer_classification_id"""
        return group_by
