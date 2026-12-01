##############################################################################
# For copyright and license notices, see __manifest__.py file in root directory
##############################################################################

from odoo import fields, models


class CRMStage(models.Model):
    _inherit = "crm.stage"

    code = fields.Char(string="Code", required=True, copy=False)
