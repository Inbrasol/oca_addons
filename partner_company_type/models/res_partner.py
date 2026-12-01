# Copyright 2017-2018 ACSONE SA/NV
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class ResPartner(models.Model):
    _inherit = "res.partner"

    partner_company_type_id = fields.Many2one(
        comodel_name="res.partner.company.type", string="Tipo de Empresa"
    )
    partner_client_type_id = fields.Many2one(
        comodel_name="res.partner.client.type", string="Tipo de Cliente"
    )
    partner_company_profile_id = fields.Many2one(
        comodel_name="res.partner.company.profile", string="Perfil de Empresa"
    )
    partner_client_profile_id = fields.Many2one(
        comodel_name="res.partner.client.profile", string="Perfil de Cliente"
    )