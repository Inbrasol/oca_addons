# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class ResUsers(models.Model):
    _inherit = "res.users"

    # Relación autorreferencial: el usuario solicitante (user_id) apunta a los
    # usuarios que aprueban sus órdenes de compra (approver_id).
    purchase_approver_ids = fields.Many2many(
        "res.users",
        "res_users_purchase_approver_rel",
        "user_id",
        "approver_id",
        string="Aprobadores de compras",
        domain=[("share", "=", False)],
        help="Usuarios que aprueban o rechazan las órdenes de compra "
        "solicitadas por este usuario.\n"
        "Solo se tiene en cuenta si la opción 'Aprobador por usuario' está "
        "activa en Ajustes > Compras. Si se deja vacío, se usa la lista de "
        "aprobadores de la compañía.",
    )
