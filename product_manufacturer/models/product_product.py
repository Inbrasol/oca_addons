# Campos de Fabricante en producto
from odoo import fields, models


class ProductProduct(models.Model):
    _inherit = "product.product"

    manufacturer_category_id = fields.Many2one(
        comodel_name="manufacturer.product.category",
        string="Categoría de Fabricante",
    )
    manufacturer_classification_id = fields.Many2one(
        comodel_name="manufacturer.product.classification",
        string="Clasificación de Producto del Fabricante",
    )
    manufacturer_id = fields.Many2one(
        comodel_name="res.partner",
        string="Fabricante",
        domain="[('category_id.name', '=', 'Fabricante')]",
    )
    holder_id = fields.Many2one(
        comodel_name="res.partner",
        string="Titular",
        domain="[('category_id.name', '=', 'Titular')]",
    )
    manufacturer_pname = fields.Char(string="Nombre de Producto del Fabricante")
    manufacturer_pref = fields.Char(string="Código de Producto del Fabricante")
    manufacturer_purl = fields.Char(string="URL de Producto del Fabricante")
