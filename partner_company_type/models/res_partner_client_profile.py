# Copyright 2017-2018 ACSONE SA/NV
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class ResPartnerClientProfile(models.Model):
    _name = "res.partner.client.profile"
    _description = "Partner Client Profile"

    name = fields.Char(string="Título", required=True, translate=True)
    shortcut = fields.Char(string="Abreviatura", translate=True)

    _name_uniq = models.Constraint(
        "unique (name)",
        "¡El Perfil de Cliente ya existe!",
    )
