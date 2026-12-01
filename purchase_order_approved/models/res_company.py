# Copyright 2017 ForgeFlow S.L.
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class ResCompany(models.Model):
    _inherit = "res.company"

    purchase_approve_active = fields.Boolean(
        string="Use State 'Approved' in Purchase Orders",
        help="Adds an extra state in purchase orders previous to 'Purchase "
        "Order'. After confirming and approving a purchase order it will "
        "go to state 'Approved'. In this state the incoming shipments "
        "are not created yet and you still can go back to draft. You "
        "can release the creation of the incoming shipments moving the "
        "purchase order to state 'Purchase Order'.",
    )
    purchase_approver_ids = fields.Many2many(
        "res.users",
        "res_company_purchase_approver_rel",
        "company_id",
        "user_id",
        string="Aprobadores de compras",
        domain=[("share", "=", False)],
        help="Usuarios autorizados a aprobar o rechazar órdenes de compra.\n"
        "Si se deja vacío, se conserva el comportamiento estándar de Odoo "
        "(cualquier usuario del grupo 'Compras / Administrador').",
    )
    purchase_approver_by_user = fields.Boolean(
        string="Aprobador por usuario",
        help="Toma los aprobadores de la ficha del usuario que solicita la "
        "orden (pestaña 'Compras' del usuario) en lugar de la lista de "
        "aprobadores de la compañía.\n"
        "Si el solicitante no tiene aprobadores definidos, se usa la lista de "
        "la compañía como respaldo.",
    )
    purchase_approve_notification_type = fields.Selection(
        selection=[
            ("none", "No notificar"),
            ("inbox", "Notificación de Odoo"),
            ("email", "Correo electrónico"),
        ],
        string="Canal de notificación de compras",
        default="email",
        required=True,
        help="Canal por el que se entrega el mensaje de aprobación/rechazo/"
        "liberación de la orden de compra:\n"
        "- No notificar: no se envía ningún mensaje (la notificación push "
        "se sigue enviando si está activa).\n"
        "- Notificación de Odoo: se muestra en la bandeja de entrada del "
        "usuario, sin enviar correo.\n"
        "- Correo electrónico: se fuerza el envío por correo.",
    )
    purchase_approve_push_active = fields.Boolean(
        string="Notificación push de compras",
        default=True,
        help="Envía una notificación push al móvil o navegador del aprobador "
        "y del solicitante en cada evento de aprobación.\n"
        "Es independiente del canal anterior: se puede tener correo + push.\n"
        "Requiere que las claves VAPID de notificaciones push estén "
        "configuradas en Ajustes > General y que el usuario haya aceptado "
        "las notificaciones en la app móvil o el navegador.",
    )
