# Copyright 2018 ForgeFlow S.L.
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    purchase_approve_active = fields.Boolean(
        related="company_id.purchase_approve_active",
        string="State 'Approved' in Purchase Orders",
        readonly=False,
    )
    purchase_approve_notification_type = fields.Selection(
        related="company_id.purchase_approve_notification_type",
        string="Canal de notificación de compras",
        readonly=False,
    )
    purchase_approve_push_active = fields.Boolean(
        related="company_id.purchase_approve_push_active",
        string="Notificación push de compras",
        readonly=False,
    )
    purchase_approver_by_user = fields.Boolean(
        related="company_id.purchase_approver_by_user",
        string="Aprobador por usuario",
        readonly=False,
    )
    purchase_approver_ids = fields.Many2many(
        related="company_id.purchase_approver_ids",
        string="Aprobadores de compras",
        readonly=False,
    )
