from odoo import fields, models


class ResCompany(models.Model):
    _inherit = "res.company"

    display_discount_with_tax = fields.Boolean(string="Mostrar el descuento con impuestos")
    report_total_without_discount = fields.Boolean(string="Informe: Total Sin Descuento")
