# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, fields, models
from odoo.exceptions import UserError


class PurchaseOrderRejectWizard(models.TransientModel):
    _name = "purchase.order.reject.wizard"
    _description = "Wizard de Rechazo de Orden de Compra"

    order_id = fields.Many2one(
        "purchase.order",
        required=True,
        string="Orden de Compra",
    )
    reason = fields.Text(
        "Motivo de Rechazo",
        required=True,
    )

    def action_confirm(self):
        """Rechaza la OC y cierra el wizard."""
        if not self.reason or not self.reason.strip():
            raise UserError(_("Debe ingresar un motivo de rechazo."))
        self.order_id.action_reject(self.reason.strip())
        return {"type": "ir.actions.act_window_close"}
