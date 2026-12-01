# Copyright 2026 INBRASOL
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
from odoo.exceptions import UserError
from odoo.fields import Command
from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestAutoLotWizard(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.warehouse = cls.env["stock.warehouse"].search(
            [("company_id", "=", cls.env.company.id)], limit=1
        )
        # Neither the operation type nor the product are flagged.
        cls.picking_type = cls.warehouse.in_type_id
        cls.picking_type.auto_create_lot = False
        cls.lot_product = cls.env["product.product"].create(
            {"name": "Con lote", "is_storable": True, "tracking": "lot"}
        )
        cls.plain_product = cls.env["product.product"].create(
            {"name": "Sin lote", "is_storable": True}
        )

    def _picking(self):
        supplier = self.env.ref("stock.stock_location_suppliers")
        stock = self.warehouse.lot_stock_id
        return self.env["stock.picking"].create(
            {
                "picking_type_id": self.picking_type.id,
                "location_id": supplier.id,
                "location_dest_id": stock.id,
                "move_ids": [
                    Command.create(
                        {
                            "product_id": product.id,
                            "product_uom_qty": 5,
                            "location_id": supplier.id,
                            "location_dest_id": stock.id,
                        }
                    )
                    for product in (self.lot_product, self.plain_product)
                ],
            }
        )

    def _wizard(self, pickings, **vals):
        return (
            self.env["stock.picking.auto.lot.wizard"]
            .with_context(active_model="stock.picking", active_ids=pickings.ids)
            .create(vals)
        )

    def test_creates_lots_without_flags(self):
        pickings = self._picking() | self._picking()
        wizard = self._wizard(pickings, validate=True)
        wizard.action_create_lots()
        self.assertEqual(set(pickings.mapped("state")), {"done"})
        lines = pickings.move_line_ids.filtered(lambda ml: ml.product_id == self.lot_product)
        self.assertEqual(len(lines.lot_id), 2)
        self.assertFalse(pickings.move_line_ids.filtered(lambda ml: ml.product_id == self.plain_product).lot_id)
        # Nothing stays configured for the next operations.
        self.assertFalse(self.picking_type.auto_create_lot)
        self.assertFalse(self.lot_product.auto_create_lot)

    def test_uses_product_prefix(self):
        # "Custom Lot/Serial" on the product creates its own sequence.
        self.lot_product.product_tmpl_id.serial_prefix_format = "LTN"
        picking = self._picking()
        self._wizard(picking).action_create_lots()
        lot = picking.move_line_ids.filtered(lambda ml: ml.product_id == self.lot_product).lot_id
        self.assertTrue(lot.name.startswith("LTN"), lot.name)

    def test_uses_standard_sequence_prefix(self):
        self.env.ref("stock.sequence_production_lots").prefix = "LTN"
        picking = self._picking()
        self._wizard(picking).action_create_lots()
        lot = picking.move_line_ids.filtered(lambda ml: ml.product_id == self.lot_product).lot_id
        self.assertTrue(lot.name.startswith("LTN"), lot.name)

    def test_keeps_existing_lots(self):
        picking = self._picking()
        picking.action_confirm()
        line = picking.move_line_ids.filtered(lambda ml: ml.product_id == self.lot_product)
        line.lot_name = "MANUAL-1"
        with self.assertRaises(UserError):
            self._wizard(picking).action_create_lots()
        self.assertEqual(line.lot_name, "MANUAL-1")
