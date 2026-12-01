# Copyright 2017-2018 ACSONE SA/NV
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class ResPartnerCompanyProfile(models.Model):
    _name = "res.partner.company.profile"
    _description = "Partner Company Profile"

    name = fields.Char(string="Nombre", required=True, translate=True)
    shortcut = fields.Char(string="Abreviatura", translate=True)

    _name_uniq = models.Constraint(
        "unique (name)",
        "Partner Company Profile already exists!",
    )
