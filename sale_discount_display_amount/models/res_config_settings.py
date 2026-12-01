from odoo import fields, models


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    display_discount_with_tax = fields.Boolean(
        string="Mostrar el descuento con impuestos",
        help="Active este campo para mostrar el descuento con impuestos",
        related="company_id.display_discount_with_tax",
        readonly=False,
    )
    report_total_without_discount = fields.Boolean(
        string="Informe: Total Sin Descuento",
        help='Mostrar "Total Sin Descuento" en el informe',
        related="company_id.report_total_without_discount",
        readonly=False,
    )
