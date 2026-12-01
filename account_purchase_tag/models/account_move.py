from odoo import models,fields,api

class AccountMove(models.Model):
    _inherit = 'account.move'

    # Aquí puedes agregar tus campos o métodos personalizados
    purchase_tag_ids = fields.Many2many(
        comodel_name="purchase.tag",
        relation="account_move_purchase_tag_rel",
        column1="account_move_id",
        column2="tag_id",
        string="Purchase Tags",
    )

    @api.model
    def _search_purchase_tag_ids(self, operator, value):
        # Buscar tags por nombre
        tag_ids = self.env['purchase.tag'].search([('name', operator, value)]).ids
        return [('purchase_tag_ids', 'in', tag_ids)]