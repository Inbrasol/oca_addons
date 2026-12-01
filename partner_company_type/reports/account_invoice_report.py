# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl.html)

from odoo import api, fields, models
from odoo.tools import SQL


class AccountInvoiceReport(models.Model):
    _inherit = "account.invoice.report"

    partner_company_type_id = fields.Many2one(
        comodel_name="res.partner.company.type",
        string="Tipo de Empresa",
    )
    partner_client_type_id = fields.Many2one(
        comodel_name="res.partner.client.type",
        string="Tipo de Cliente",
    )
    partner_company_profile_id = fields.Many2one(
        comodel_name="res.partner.company.profile",
        string="Perfil de Empresa",
    )
    partner_client_profile_id = fields.Many2one(
        comodel_name="res.partner.client.profile",
        string="Perfil de Cliente",
    )

    @api.model
    def _select(self) -> SQL:
        return SQL(
            """%s,
            partner.partner_company_type_id as partner_company_type_id,
            partner.partner_client_type_id as partner_client_type_id,
            partner.partner_company_profile_id as partner_company_profile_id,
            partner.partner_client_profile_id as partner_client_profile_id""",
            super()._select(),
        )

    @api.model
    def _group_by(self) -> SQL:
        return SQL(
            """%s,
            partner.partner_company_type_id,
            partner.partner_client_type_id,
            partner.partner_company_profile_id,
            partner.partner_client_profile_id""",
            super()._group_by(),
        )
