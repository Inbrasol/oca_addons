# Copyright 2026 INBRASOL
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
from lxml import etree

from odoo.fields import Command
from odoo.tests import Form, TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestPricelistItemUom(TransactionCase):
    """Unidad a S/ 10 y Caja de 6 a S/ 50: la caja no vale 6 x 10."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.env.user.group_ids += cls.env.ref("product.group_product_pricelist")
        cls.env.user.group_ids += cls.env.ref("uom.group_uom")
        cls.unit = cls.env.ref("uom.product_uom_unit")
        cls.box = cls.env["uom.uom"].create({
            "name": "Caja x6", "relative_factor": 6, "relative_uom_id": cls.unit.id,
        })
        cls.big_box = cls.env["uom.uom"].create({
            "name": "Caja x24", "relative_factor": 24, "relative_uom_id": cls.unit.id,
        })
        cls.product = cls.env["product.product"].create({
            "name": "Producto con caja",
            "uom_id": cls.unit.id,
            "uom_ids": [Command.set((cls.box | cls.big_box).ids)],
            "list_price": 12.0,
            "taxes_id": [Command.clear()],
        })
        cls.pricelist = cls.env["product.pricelist"].create({"name": "Tarifa UdM"})
        cls.unit_rule = cls._rule(10.0)
        cls.box_rule = cls._rule(50.0, cls.box)

    @classmethod
    def _rule(cls, price, uom=None, min_quantity=0, **vals):
        return cls.env["product.pricelist.item"].create({
            "pricelist_id": cls.pricelist.id,
            "applied_on": "1_product",
            "product_tmpl_id": cls.product.product_tmpl_id.id,
            "compute_price": "fixed",
            "fixed_price": price,
            "min_quantity": min_quantity,
            "product_uom_id": uom.id if uom else False,
            **vals,
        })

    def _price(self, qty, uom=None, product=None):
        return self.pricelist._get_product_price(product or self.product, qty, uom=uom)

    def test_price_per_uom(self):
        self.assertEqual(self._price(1, self.box), 50.0)
        self.assertEqual(self._price(1, self.unit), 10.0)
        self.assertEqual(self._price(6, self.unit), 10.0)
        self.assertEqual(self._price(1), 10.0)

    def test_other_uom_converts_from_base(self):
        self.assertEqual(self._price(1, self.big_box), 240.0)

    def test_min_quantity_in_rule_uom(self):
        self._rule(45.0, self.box, min_quantity=3)
        self.assertEqual(self._price(2, self.box), 50.0)
        self.assertEqual(self._price(3, self.box), 45.0)

    def test_min_quantity_not_reached_falls_back_to_base(self):
        self.box_rule.min_quantity = 2
        self.assertEqual(self._price(1, self.box), 60.0)

    def test_uom_rule_wins_over_base_scale(self):
        """El escalón de 6 unidades no le gana al precio de 1 Caja."""
        self._rule(9.0, min_quantity=6)
        self.assertEqual(self._price(1, self.box), 50.0)
        self.assertEqual(self._price(6, self.unit), 9.0)

    def test_base_uom_rule_is_a_normal_scale(self):
        self._rule(8.0, self.unit, min_quantity=12)
        self.assertEqual(self._price(11, self.unit), 10.0)
        self.assertEqual(self._price(12, self.unit), 8.0)

    def test_variant_rule_keeps_priority_over_template_uom_rule(self):
        self._rule(7.0, applied_on="0_product_variant", product_id=self.product.id)
        self.assertEqual(self._price(1, self.box), 42.0)

    def test_percentage_rule_per_uom(self):
        self.box_rule.write({"compute_price": "percentage", "percent_price": 50.0})
        self.assertEqual(self._price(1, self.box), 36.0)

    def test_chained_pricelist(self):
        chained = self.env["product.pricelist"].create({
            "name": "Encadenada",
            "item_ids": [Command.create({
                "applied_on": "3_global",
                "compute_price": "formula",
                "base": "pricelist",
                "base_pricelist_id": self.pricelist.id,
                "price_discount": 10.0,
            })],
        })
        self.assertAlmostEqual(
            chained._get_product_price(self.product, 1, uom=self.box), 45.0)
        self.assertAlmostEqual(
            chained._get_product_price(self.product, 1, uom=self.unit), 9.0)

    def test_batch_with_different_base_uoms(self):
        """Para un producto cuya base es la Caja, la Caja es una escala normal."""
        boxed = self.env["product.product"].create({
            "name": "Se almacena en cajas", "uom_id": self.box.id, "list_price": 99.0,
        })
        for price, qty, uom in ((80.0, 0, self.box), (70.0, 5, None)):
            self._rule(price, uom, qty, product_tmpl_id=boxed.product_tmpl_id.id)
        prices = self.pricelist._get_products_price(
            self.product | boxed, 5, uom=self.box)
        self.assertEqual(prices, {self.product.id: 50.0, boxed.id: 70.0})

    def test_sale_order_line(self):
        order = self.env["sale.order"].create({
            "partner_id": self.env["res.partner"].create({"name": "Cliente"}).id,
            "pricelist_id": self.pricelist.id,
            "order_line": [Command.create({
                "product_id": self.product.id,
                "product_uom_id": self.box.id,
                "product_uom_qty": 2,
            })],
        })
        line = order.order_line
        self.assertEqual(line.pricelist_item_id, self.box_rule)
        self.assertEqual(line.price_unit, 50.0)
        self.assertEqual(order.amount_untaxed, 100.0)
        line.product_uom_id = self.unit
        self.assertEqual(line.pricelist_item_id, self.unit_rule)
        self.assertEqual(line.price_unit, 10.0)

    def test_single_prices_tab_with_uom(self):
        for model in ("product.template", "product.product"):
            arch = etree.fromstring(self.env[model].get_view(view_type="form")["arch"])
            self.assertFalse(arch.xpath("//page[@name='uom_pricelist']"))
            self.assertTrue(arch.xpath(
                "//page[@name='sales_price']//field[@name='pricelist_rule_ids']"
                "/list/field[@name='product_uom_id']"
            ), model)

    def test_create_uom_price_from_product_form(self):
        with Form(self.product.product_tmpl_id) as product_form:
            with product_form.pricelist_rule_ids.new() as rule_form:
                rule_form.pricelist_id = self.pricelist
                rule_form.fixed_price = 180.0
                rule_form.product_uom_id = self.big_box
        self.assertEqual(self._price(1, self.big_box), 180.0)
