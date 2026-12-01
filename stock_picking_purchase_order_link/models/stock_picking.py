# Copyright 2021 ForgeFlow S.L.
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import models


class StockPicking(models.Model):
    _inherit = "stock.picking"

    def action_view_purchase_order(self):
        self.ensure_one()
        ctx = self.env.context.copy()
        ctx.pop("default_picking_id", False)
        return self.with_context(**ctx).purchase_id.get_formview_action()
