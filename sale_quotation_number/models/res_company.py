# © 2010-2012 Andy Lu <andy.lu@elico-corp.com> (Elico Corp)
# © 2013 Agile Business Group sagl (<http://www.agilebg.com>)
# © 2017 valentin vinagre  <valentin.vinagre@qubiq.es> (QubiQ)
# © 2020 Manuel Regidor  <manuel.regidor@sygel.es>
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl)

from odoo import fields, models


class ResCompany(models.Model):
    _inherit = "res.company"

    keep_name_so = fields.Boolean(
        string="Misma numeración para cotizaciones y pedidos",
        help="Desmárquelo para numerar las cotizaciones con su propia secuencia "
        "(SQ…). Al confirmar, el pedido recibe el número de venta y la "
        "cotización queda en Origen.",
        default=True,
    )


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    keep_name_so = fields.Boolean(
        related="company_id.keep_name_so",
        readonly=False,
    )

    def action_open_quotation_sequence(self):
        """Open the quotation sequence (prefix, padding, next number)."""
        sequence = self.env["sale.order"].with_company(self.company_id).new(
            {"company_id": self.company_id.id}
        )._get_quotation_sequence()
        return {
            "type": "ir.actions.act_window",
            "name": self.env._("Secuencia de cotizaciones"),
            "res_model": "ir.sequence",
            "view_mode": "form",
            "res_id": sequence.id,
            "target": "current",
        }
