# Copyright 2017-2018 ACSONE SA/NV
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class ResPartnerClientType(models.Model):
    _name = "res.partner.client.type"
    _description = "Partner Client Type"

    name = fields.Char(string="Nombre", required=True, translate=True)
    shortcut = fields.Char(string="Abreviatura", translate=True)

    _name_uniq = models.Constraint(
        "unique (name)",
        "Partner Client Type already exists!",
    )
