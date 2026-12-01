# Copyright 2022 ForgeFlow S.L.
#   (http://www.forgeflow.com)
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).

from odoo import fields, models


class PurchaseOrder(models.Model):
    _inherit = "purchase.order"

    def action_create_invoice(self, attachment_ids=False):
        # Odoo 19 pasa attachment_ids al subir el PDF del proveedor en la compra.
        res = super().action_create_invoice(attachment_ids=attachment_ids)
        for order in self:
            invoices = order.invoice_ids
            for invoice in invoices:
                invoice.purchase_tag_ids = [(6, 0, order.tag_ids.ids)]
        return res
