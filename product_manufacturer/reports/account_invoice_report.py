# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl.html)

from odoo import api, fields, models
from odoo.tools import SQL


class AccountInvoiceReport(models.Model):
    _inherit = "account.invoice.report"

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

    @api.model
    def _select(self) -> SQL:
        return SQL(
            """%s,
            template.manufacturer_id as manufacturer_id,
            template.holder_id as holder_id,
            template.manufacturer_category_id as manufacturer_category_id,
            template.manufacturer_classification_id as manufacturer_classification_id""",
            super()._select(),
        )

    @api.model
    def _group_by(self) -> SQL:
        return SQL(
            """%s,
            template.manufacturer_id,
            template.holder_id,
            template.manufacturer_category_id,
            template.manufacturer_classification_id""",
            super()._group_by(),
        )
