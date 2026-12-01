# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class PurchaseOrderLog(models.Model):
    _name = "purchase.order.log"
    _description = "Historial de Aprobación de OC"
    _order = "date desc"
    _rec_name = "action"

    order_id = fields.Many2one(
        "purchase.order",
        required=True,
        ondelete="cascade",
        index=True,
        string="Orden de Compra",
    )
    date = fields.Datetime(
        default=fields.Datetime.now,
        readonly=True,
        string="Fecha",
    )
    user_id = fields.Many2one(
        "res.users",
        default=lambda self: self.env.user,
        readonly=True,
        string="Usuario",
    )
    action = fields.Selection(
        [
            ("request", "Solicitud"),
            ("approve", "Aprobación"),
            ("reject", "Rechazo"),
            ("release", "Liberación"),
        ],
        required=True,
        string="Acción",
    )
    notes = fields.Text("Motivo / Notas")
