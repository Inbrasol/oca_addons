# Copyright 2024 Quartile Limited
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import models


class StockMoveLine(models.Model):
    _inherit = "stock.move.line"

    def _get_lot_sequence(self):
        """Next lot name: the product's own sequence ("Custom Lot/Serial" on the
        product form) or, failing that, the standard "Serial Numbers" one.

        Odoo creates every per-product sequence with the same code
        ``stock.lot.serial``, so ``next_by_code`` could pick any of them.
        """
        self.ensure_one()
        sequence = self.product_id.lot_sequence_id or self.env.ref(
            "stock.sequence_production_lots", raise_if_not_found=False
        )
        if sequence:
            return sequence.next_by_id()
        return self.env["ir.sequence"].next_by_code("stock.lot.serial")
