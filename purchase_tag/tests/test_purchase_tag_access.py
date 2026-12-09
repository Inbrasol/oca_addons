from odoo import Command
from odoo.exceptions import AccessError
from odoo.tests import TransactionCase, new_test_user, tagged


@tagged("post_install", "-at_install")
class TestPurchaseTagAccess(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.vendor = cls.env["res.partner"].create({"name": "Proveedor etiquetas"})
        cls.purchase_user = new_test_user(
            cls.env,
            login="purchase_tag_user",
            groups="base.group_user,purchase.group_purchase_user",
        )
        cls.internal_user = new_test_user(
            cls.env, login="purchase_tag_internal", groups="base.group_user"
        )

    def test_purchase_user_creates_order_with_main_tag(self):
        order = (
            self.env["purchase.order"]
            .with_user(self.purchase_user)
            .create({"partner_id": self.vendor.id})
        )
        self.assertTrue(order.tag_id)
        self.assertEqual(order.tag_id.name, order.name)

    def test_purchase_user_manages_tags(self):
        Tag = self.env["purchase.tag"].with_user(self.purchase_user)
        tag = Tag.create({"name": "Obra prueba"})
        tag.write({"name": "Obra prueba 2"})
        order = (
            self.env["purchase.order"]
            .with_user(self.purchase_user)
            .create({"partner_id": self.vendor.id, "tag_ids": [Command.link(tag.id)]})
        )
        self.assertIn(tag, order.tag_ids)
        with self.assertRaises(AccessError):
            tag.unlink()

    def test_internal_user_only_reads_tags(self):
        tag = self.env["purchase.tag"].create({"name": "Solo lectura"})
        self.assertEqual(tag.with_user(self.internal_user).name, "Solo lectura")
        with self.assertRaises(AccessError):
            self.env["purchase.tag"].with_user(self.internal_user).create(
                {"name": "No permitido"}
            )
