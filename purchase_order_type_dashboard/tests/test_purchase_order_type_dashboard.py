# © 2021 Solvos Consultoría Informática (<http://www.solvos.es>)
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).

from odoo import Command, fields
from odoo.tests import tagged

from odoo.addons.base.tests.common import BaseCommon


@tagged("post_install", "-at_install")
class TestPurchaseOrderTypeDashboard(BaseCommon):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.partner1 = cls.env["res.partner"].create({"name": "Proveedor tablero"})
        cls.products = cls.env["product.product"].create(
            [
                {"name": "Producto tablero %s" % i, "type": "consu", "purchase_method": "receive"}
                for i in range(3)
            ]
        )
        cls.type1 = cls.env.ref("purchase_order_type.po_type_regular")

    def test_purchase_order_type_dashboard(self):
        po_type1_rfq_count = self.type1.state_rfq_po_count
        purchase = self._create_purchase(
            [(self.products[0], 1), (self.products[1], 5), (self.products[2], 8)]
        )
        self.type1.invalidate_recordset()
        self.assertEqual(self.type1.state_rfq_po_count, po_type1_rfq_count + 1)

        purchase.button_confirm()
        self.type1.invalidate_recordset()
        po_type1_is_no_count = self.type1.invoice_status_no_po_count
        po_type1_is_ti_count = self.type1.invoice_status_ti_po_count
        purchase.order_line[0].qty_received = 1.0
        purchase.flush_recordset()
        self.type1.invalidate_recordset()
        self.assertEqual(
            self.type1.invoice_status_no_po_count, po_type1_is_no_count - 1
        )
        self.assertEqual(
            self.type1.invoice_status_ti_po_count, po_type1_is_ti_count + 1
        )

    def _create_purchase(self, line_products):
        """Create a purchase order.
        ``line_products`` is a list of tuple [(product, qty)]
        """
        return self.env["purchase.order"].create(
            {
                "partner_id": self.partner1.id,
                "order_type": self.type1.id,
                "order_line": [
                    Command.create(
                        {
                            "name": product.name,
                            "product_id": product.id,
                            "product_qty": qty,
                            "product_uom_id": product.uom_id.id,
                            "price_unit": 100,
                            "date_planned": fields.Datetime.now(),
                        }
                    )
                    for product, qty in line_products
                ],
            }
        )
