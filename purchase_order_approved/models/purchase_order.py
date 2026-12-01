# Copyright 2017 ForgeFlow S.L.
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

import logging

from odoo import _, api, fields, models
from odoo.exceptions import UserError
from odoo.tools import format_amount

_logger = logging.getLogger(__name__)

# Evento del flujo de aprobación -> plantilla de correo que lo comunica.
PO_NOTIFY_TEMPLATES = {
    "request": "purchase_order_approved.mail_template_po_to_approve",
    "approve": "purchase_order_approved.mail_template_po_approved",
    "reject": "purchase_order_approved.mail_template_po_rejected",
    "release": "purchase_order_approved.mail_template_po_released",
}


class PurchaseOrder(models.Model):
    _inherit = "purchase.order"

    # Mantiene el estado 'approved' y agrega 'rejected'.
    # La tupla ("purchase",) conserva el orden original del core.
    state = fields.Selection(
        selection_add=[
            ("approved", "Aprobado"),
            ("rejected", "Rechazada"),
            ("purchase",),
        ],
        ondelete={
            "approved": "set draft",
            "rejected": "set draft",
        },
    )

    requested_by = fields.Many2one(
        "res.users",
        string="Solicitado por",
        copy=False,
        readonly=True,
        help="Usuario que confirmó y solicitó la aprobación de esta orden.",
    )
    approved_by = fields.Many2one(
        "res.users",
        string="Aprobado por",
        copy=False,
        readonly=True,
        help="Usuario que aprobó la orden.",
    )
    log_ids = fields.One2many(
        "purchase.order.log",
        "order_id",
        string="Histórico",
    )
    user_can_approve = fields.Boolean(
        string="Puede aprobar",
        compute="_compute_user_can_approve",
        help="Técnico: True si el usuario actual está autorizado a aprobar o "
        "rechazar esta orden. Controla la visibilidad de los botones.",
    )

    approval_required = fields.Boolean(
        string="Requiere aprobación",
        compute="_compute_approval_required",
        help="Técnico: al confirmar, la orden quedará 'Por aprobar' en lugar "
        "de confirmarse. Muestra 'Enviar a aprobación' en lugar de 'Confirmar'.",
    )

    @api.depends_context("uid")
    @api.depends(
        "state",
        "company_id",
        "company_id.po_double_validation",
        "company_id.po_double_validation_amount",
        "company_id.purchase_approve_active",
        "partner_id.purchase_requires_second_approval",
        "amount_total",
        "currency_id",
        "date_order",
    )
    def _compute_approval_required(self):
        for order in self:
            order.approval_required = order._needs_approval()

    def _needs_approval(self):
        """True cuando confirmar esta orden la deja 'Por aprobar'.

        Es exactamente la condición que usa `button_confirm`: si la orden no
        puede aprobarse sola (`_approval_allowed`), queda esperando aprobación."""
        self.ensure_one()
        if self.state not in ("draft", "sent"):
            return False
        return not self._approval_allowed()

    def action_send_for_approval(self):
        """'Enviar a aprobación': sustituye a 'Confirmar' en las órdenes que
        requieren aprobación. Por debajo es la misma confirmación."""
        for order in self:
            if order.state not in ("draft", "sent"):
                raise UserError(
                    _(
                        "La orden %(order)s ya fue enviada a aprobación.",
                        order=order.display_name,
                    )
                )
            if not order._needs_approval():
                raise UserError(
                    _(
                        "La orden %(order)s no requiere aprobación: confírmela "
                        "directamente.",
                        order=order.display_name,
                    )
                )
        return self.with_context(validate_analytic=True).button_confirm()

    @api.depends_context("uid")
    @api.depends(
        "company_id",
        "company_id.purchase_approver_by_user",
        "company_id.purchase_approver_ids",
        "requested_by",
        "requested_by.purchase_approver_ids",
        "user_id",
        "user_id.purchase_approver_ids",
    )
    def _compute_user_can_approve(self):
        for rec in self:
            approvers = rec._po_approvers()
            if approvers:
                rec.user_can_approve = self.env.user in approvers
            else:
                # Sin lista configurada: comportamiento estándar de Odoo.
                rec.user_can_approve = self.env.user.has_group(
                    "purchase.group_purchase_manager"
                )

    def _po_approvers(self):
        """Aprobadores efectivos de esta orden.

        Cascada de resolución:
        1. Si la compañía activa `purchase_approver_by_user`, los aprobadores
           definidos en la ficha del usuario solicitante (`requested_by`, o el
           comprador `user_id` mientras la orden no se haya confirmado).
        2. En cualquier otro caso —o si ese usuario no tiene aprobadores— la
           lista de aprobadores de la compañía.

        Devuelve un recordset vacío cuando no hay ninguna lista configurada;
        quien llama decide entonces el comportamiento estándar de Odoo
        (grupo 'Compras / Administrador')."""
        self.ensure_one()
        if self.company_id.purchase_approver_by_user:
            requester = self.requested_by or self.user_id
            # sudo: un usuario interno cualquiera debe poder resolver quién
            # aprueba su orden sin tener acceso de lectura a otros usuarios.
            approvers = requester.sudo().purchase_approver_ids
            if approvers:
                return self.env["res.users"].browse(approvers.ids)
        return self.company_id.purchase_approver_ids

    def _get_approver_users(self):
        """Usuarios que deben ser notificados para aprobar esta orden.

        Se usan los aprobadores efectivos (ver `_po_approvers`); si no hay
        ninguno configurado se cae a los administradores de compras de la
        compañía, de modo que la solicitud nunca quede sin destinatario."""
        self.ensure_one()
        approvers = self._po_approvers()
        if approvers:
            return approvers
        # Odoo 19: res.users.groups_id -> group_ids; all_group_ids incluye
        # además los grupos heredados vía implied_ids.
        manager_group = self.env.ref(
            "purchase.group_purchase_manager", raise_if_not_found=False
        )
        if not manager_group:
            return self.env["res.users"]
        return self.env["res.users"].search(
            [
                ("all_group_ids", "in", manager_group.id),
                ("company_ids", "in", self.company_id.id),
                ("share", "=", False),
            ]
        )

    # -------------------------------------------------------------------------
    # Lógica de aprobación (OCA original, sin cambios funcionales)
    # -------------------------------------------------------------------------

    def _requires_second_approval(self):
        """True cuando esta orden debe pasar por el estado intermedio 'approved'.

        Reconoce AMBAS configuraciones:
        - purchase_approve_active  (campo OCA en res.company)
        - po_double_validation == 'two_step'  (campo nativo Odoo 19)
        """
        self.ensure_one()
        partner_requires = (
            self.partner_id.purchase_requires_second_approval == "always"
        )
        company_requires = (
            self.partner_id.purchase_requires_second_approval == "based_on_company"
            and (
                self.company_id.purchase_approve_active
                or self.company_id.po_double_validation == "two_step"
            )
        )
        return partner_requires or company_requires

    def _approval_allowed(self):
        """Bloquea el auto-aprobado cuando se requieren 2 pasos.
        Excepción: si la orden ya está en 'approved', se permite la liberación."""
        if self.state == "approved":
            return True
        if self._requires_second_approval():
            return False
        return super()._approval_allowed()

    def button_confirm(self):
        for rec in self:
            if not rec.requested_by:
                rec.requested_by = self.env.user
        result = super().button_confirm()
        # Registrar y notificar a los aprobadores cuando la OC queda en espera.
        for rec in self:
            if rec.state == "to approve":
                rec._po_log("request", _("Solicitud de aprobación enviada."))
                rec._po_notify_event(
                    "request",
                    partners=rec._get_approver_users().partner_id,
                    push_title=_("Aprobación pendiente: %(name)s", name=rec.name or ""),
                    push_body=rec._po_push_summary(),
                )
        return result

    def button_release(self):
        for rec in self:
            rec._po_log("release", _("Orden liberada como Orden de Compra."))
            rec._po_notify_event(
                "release",
                push_title=_("Orden confirmada: %(name)s", name=rec.name or ""),
                push_body=_(
                    "Tu solicitud fue liberada como Orden de Compra definitiva."
                ),
            )
        return super().button_approve()

    def button_approve(self, force=False):
        self._ensure_approver()
        two_steps_ids = []
        for rec in self:
            if rec.state != "approved" and rec._requires_second_approval():
                two_steps_ids.append(rec.id)
        two_steps = self.browse(two_steps_ids)
        two_steps.write({"state": "approved", "approved_by": self.env.uid})
        two_steps._po_log("approve", _("Orden aprobada."))
        for rec in two_steps:
            rec._po_notify_event(
                "approve",
                push_title=_("Orden aprobada: %(name)s", name=rec.name or ""),
                push_body=_(
                    "Aprobada por %(user)s. Pendiente de liberar como Orden de Compra.",
                    user=self.env.user.name,
                ),
            )
        one_step = self - two_steps
        if one_step:
            one_step.write({"approved_by": self.env.uid})
            one_step._po_log("approve", _("Orden aprobada."))
            for rec in one_step:
                rec._po_notify_event(
                    "approve",
                    push_title=_("Orden aprobada: %(name)s", name=rec.name or ""),
                    push_body=_(
                        "Aprobada por %(user)s.", user=self.env.user.name
                    ),
                )
        return super(PurchaseOrder, one_step).button_approve(force=force)

    # -------------------------------------------------------------------------
    # Flujo de rechazo
    # -------------------------------------------------------------------------

    def action_open_reject_wizard(self):
        """Abre el wizard para ingresar el motivo de rechazo."""
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Rechazar Orden de Compra"),
            "res_model": "purchase.order.reject.wizard",
            "view_mode": "form",
            "target": "new",
            "context": {"default_order_id": self.id},
        }

    def action_reject(self, reason):
        """Rechaza la OC, registra el historial y notifica al solicitante."""
        self.ensure_one()
        self._ensure_approver()
        self.write({"state": "rejected"})
        self._po_log("reject", reason)
        self._po_notify_event(
            "reject",
            render_context={"reject_reason": reason},
            push_title=_("Orden rechazada: %(name)s", name=self.name or ""),
            push_body=_("Motivo: %(reason)s", reason=reason),
        )

    # -------------------------------------------------------------------------
    # Helpers internos
    # -------------------------------------------------------------------------

    def _ensure_approver(self):
        """Valida que el usuario actual pueda aprobar/rechazar la orden.

        Solo los aprobadores efectivos de la orden (ver `_po_approvers`) pueden
        aprobar o rechazar. Sin ninguna lista configurada se conserva el
        comportamiento estándar (grupo 'Compras / Administrador')."""
        if self.env.su:
            return
        user = self.env.user
        for rec in self:
            approvers = rec._po_approvers()
            if approvers and user not in approvers:
                raise UserError(
                    _(
                        "No estás autorizado para aprobar o rechazar la orden "
                        "%(name)s. Solo sus aprobadores designados pueden "
                        "hacerlo.",
                        name=rec.display_name,
                    )
                )

    def _po_notify_event(
        self,
        event,
        partners=None,
        render_context=None,
        push_title=None,
        push_body=None,
    ):
        """Comunica un evento del flujo de aprobación por dos vías paralelas.

        1. Mensaje en el chatter con destinatarios, entregado por el canal que
           define `res.company.purchase_approve_notification_type`
           ('none' | 'inbox' | 'email'). El contenido sale de la plantilla de
           correo asociada al evento (ver PO_NOTIFY_TEMPLATES), de modo que es
           editable desde Ajustes > Técnico > Plantillas de correo.
        2. Notificación push al móvil o navegador (`purchase_approve_push_active`),
           independiente del canal anterior. Es la vía que usa el aprobador que
           trabaja desde la app móvil.

        :param str event: clave en PO_NOTIFY_TEMPLATES.
        :param partners: destinatarios; por defecto el solicitante de la orden.
        :param dict render_context: variables extra para el render de la
            plantilla (p. ej. `reject_reason`).
        :param str push_title: título corto de la notificación push.
        :param str push_body: cuerpo corto de la notificación push.
        """
        self.ensure_one()
        if partners is None:
            partners = self.requested_by.partner_id or self.user_id.partner_id
        # Nadie se notifica a sí mismo: quien ejecuta la acción ya la conoce
        # (el core hace lo mismo con el autor del mensaje del chatter).
        partners = partners - self.env.user.partner_id
        if not partners:
            return
        self._po_notify_message(event, partners, render_context=render_context)
        self._po_push(partners, push_title, push_body)

    def _po_notify_message(self, event, partners, render_context=None):
        """Publica el mensaje del evento en el chatter y notifica a `partners`
        por el canal configurado en la compañía."""
        self.ensure_one()
        mode = self.company_id.purchase_approve_notification_type
        if mode == "none":
            return
        template = self.env.ref(
            PO_NOTIFY_TEMPLATES[event], raise_if_not_found=False
        )
        if not template:
            _logger.warning(
                "purchase_order_approved: falta la plantilla de correo del "
                "evento %r; no se notifica la orden %s.",
                event,
                self.display_name,
            )
            return
        subject = template._render_field(
            "subject", self.ids, add_context=render_context
        )[self.id]
        body = template._render_field(
            "body_html", self.ids, add_context=render_context
        )[self.id]
        self.with_context(po_approve_force_notif=mode).message_post(
            subject=subject,
            body=body,
            partner_ids=partners.ids,
            subtype_xmlid="mail.mt_note",
            email_layout_xmlid="mail.mail_notification_light",
        )

    def _po_push(self, partners, title, body):
        """Envía una notificación push (Web Push) a los dispositivos de
        `partners`: app móvil de Odoo y navegadores suscritos.

        Se envía aunque el canal del chatter sea 'email' o 'none': son
        mecanismos independientes. Requiere las claves VAPID configuradas;
        sin ellas el core devuelve 0 dispositivos y no se hace nada.
        """
        self.ensure_one()
        if not self.company_id.purchase_approve_push_active:
            return
        if not partners or not title:
            return
        devices, private_key, public_key = self._web_push_get_partners_parameters(
            partners.ids
        )
        if not devices:
            return
        # El payload se serializa con json.dumps: los términos perezosos de
        # traducción (LazyGettext) deben materializarse antes.
        payload = self._web_push_truncate_payload(
            {
                "title": str(title),
                "options": {
                    "body": str(body or ""),
                    "icon": "/web/static/img/odoo-icon-192x192.png",
                    # El service worker de mail usa model/res_id para abrir
                    # /odoo/purchase.order/<id> al tocar la notificación.
                    "data": {"model": self._name, "res_id": self.id},
                },
            }
        )
        self._web_push_send_notification(
            devices, private_key, public_key, payload=payload
        )

    def _po_push_summary(self):
        """Resumen de una línea para el cuerpo de la notificación push."""
        self.ensure_one()
        parts = [self.partner_id.display_name or ""]
        parts.append(format_amount(self.env, self.amount_total, self.currency_id))
        if self.requested_by:
            parts.append(
                str(_("solicita %(user)s", user=self.requested_by.name))
            )
        return " · ".join(p for p in parts if p)

    def _notify_get_recipients(self, message, msg_vals=False, **kwargs):
        """Fuerza el canal de notificación (correo o bandeja) cuando la
        acción de compras lo solicita vía contexto `po_approve_force_notif`."""
        recipients = super()._notify_get_recipients(
            message, msg_vals=msg_vals, **kwargs
        )
        force = self.env.context.get("po_approve_force_notif")
        if force == "email":
            for rec in recipients:
                rec["notif"] = "email"
        elif force == "inbox":
            for rec in recipients:
                # 'inbox' solo es válido para destinatarios con usuario interno;
                # a clientes/portal sin usuario se les deja su canal (correo).
                if rec.get("uid"):
                    rec["notif"] = "inbox"
        return recipients

    def _po_log(self, action, notes=""):
        """Crea un registro en el historial de la OC."""
        self.env["purchase.order.log"].sudo().create(
            [
                {
                    "order_id": rec.id,
                    "action": action,
                    "notes": notes,
                    "user_id": self.env.uid,
                }
                for rec in self
            ]
        )
