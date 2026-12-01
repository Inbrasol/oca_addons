# Categoría de Fabricante
from odoo import fields, models


class ManufacturerProductCategory(models.Model):
    _name = "manufacturer.product.category"
    _description = "Categoría de Fabricante"
    _check_company_auto = True

    name = fields.Char(string="Nombre", required=True)
    parent_id = fields.Many2one(
        "manufacturer.product.category", string="Categoría Superior"
    )
    # Solo muestra contactos con etiqueta "Fabricante"
    partner_id = fields.Many2one(
        "res.partner",
        string="Fabricante",
        domain="[('category_id.name', '=', 'Fabricante')]",
    )
    company_id = fields.Many2one(
        "res.company",
        string="Compañía",
        default=lambda self: self.env.company,
    )

class ManufacturerProductClassification(models.Model):
    _name = "manufacturer.product.classification"
    _description = "Clasificación de Producto del Fabricante"
    _check_company_auto = True

    name = fields.Char(string="Nombre", required=True)
    code = fields.Char(string="Código", required=True)
    parent_id = fields.Many2one(
        "manufacturer.product.classification", string="Clasificación Superior"
    )
    company_id = fields.Many2one(
        "res.company",
        string="Compañía",
        default=lambda self: self.env.company,
    )