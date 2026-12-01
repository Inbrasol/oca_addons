# Copyright 2018 ACSONE SA/NV
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from lxml import etree

from odoo.tests.common import TransactionCase


class TestDiscountDisplay(TransactionCase):
    def test_sale_discount_value(self):
        tax = self.env["account.tax"].create(
            {
                "name": "Tax 15%",
                "amount_type": "percent",
                "amount": 15.0,
                "type_tax_use": "sale",
            }
        )
        product1 = self.env["product.product"].create(
            {"name": "Product TEST", "type": "consu"}
        )
        customer = self.env["res.partner"].create(
            {"name": "Customer TEST", "is_company": False, "email": "test@tes.ttest"}
        )
        so = self.env["sale.order"].create({"partner_id": customer.id})
        self.env["sale.order.line"].create(
            {
                "order_id": so.id,
                "product_id": product1.id,
                "price_unit": 30.75,
                "tax_ids": [(6, 0, [tax.id])],
            }
        )

        first_line = so.order_line[0]
        first_line.discount = 10
        self.assertAlmostEqual(first_line.price_subtotal_no_discount, 30.75)
        self.assertAlmostEqual(first_line.price_total_no_discount, 35.36)
        self.assertAlmostEqual(first_line.discount_total, 3.53)
        self.assertAlmostEqual(so.price_subtotal_no_discount, 30.75)
        self.assertAlmostEqual(so.price_total_no_discount, 35.36)
        self.assertAlmostEqual(so.discount_total, 3.53)
        self.assertAlmostEqual(so.discount_subtotal, 3.07)

    def test_sale_without_discount_value(self):
        product2 = self.env["product.product"].create(
            {"name": "Product TEST", "type": "consu"}
        )
        customer2 = self.env["res.partner"].create(
            {"name": "Customer TEST", "is_company": False, "email": "test@tes.ttest"}
        )
        so2 = self.env["sale.order"].create({"partner_id": customer2.id})
        self.env["sale.order.line"].create(
            {"order_id": so2.id, "product_id": product2.id, "price_unit": 30.75}
        )
        first_line = so2.order_line[0]
        self.assertEqual(first_line.price_total_no_discount, first_line.price_total)

    def test_discount_block_in_totals_column(self):
        """The discount amounts live in Odoo's totals column, above the totals."""
        arch = self.env["sale.order"].get_views([(False, "form")])["views"]["form"]["arch"]
        tree = etree.fromstring(arch)
        total = tree.xpath("//group[@name='sale_total']")[0]
        self.assertIn("o_sale_totals_aligned", total.get("class"))
        block = total.xpath("./div[@name='sale_discount_total']")
        self.assertTrue(block, "The discount block must live in the totals column")
        tax_totals = total.xpath("./field[@name='tax_totals']")[0]
        self.assertLess(total.index(block[0]), total.index(tax_totals))
        self.assertFalse(tree.xpath("//group[@name='sale_discount_total']"))