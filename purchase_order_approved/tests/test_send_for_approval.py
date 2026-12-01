from odoo.exceptions import UserError
from odoo.fields import Command
from odoo.tests import tagged
from odoo.tests.common import TransactionCase


@tagged("post_install", "-at_install")
class TestSendForApproval(TransactionCase):
    """"Enviar a aprobación" sustituye a "Confirmar" cuando la orden quedará
    "Por aprobar", y el estado intermedio se llama "Aprobado"."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.company = cls.env.company
        cls.buyer = cls.env["res.users"].create({
            "name": "Comprador Envío",
            "login": "po_send_buyer",
            "email": "po.send.buyer@example.com",
            "company_id": cls.company.id,
            "company_ids": [Command.set(cls.company.ids)],
            "group_ids": [Command.set([
                cls.env.ref("base.group_user").id,
                cls.env.ref("purchase.group_purchase_user").id,
            ])],
        })
        cls.vendor = cls.env["res.partner"].create({
            "name": "Proveedor Envío",
            "purchase_requires_second_approval": "based_on_company",
        })
        cls.product = cls.env["product.product"].create({
            "name": "Producto Envío",
            "type": "consu",
        })
        cls.company.purchase_approve_active = False
        cls.company.po_double_validation = "one_step"

    def _make_po(self, price=100.0):
        return self.env["purchase.order"].with_user(self.buyer).create({
            "partner_id": self.vendor.id,
            "order_line": [Command.create({
                "product_id": self.product.id,
                "product_qty": 1,
                "price_unit": price,
            })],
        })

    def test_state_label_is_aprobado(self):
        labels = dict(
            self.env["purchase.order"]._fields["state"]._description_selection(self.env)
        )
        self.assertEqual(labels["approved"], "Aprobado")

    def test_no_approval_confirms_directly(self):
        po = self._make_po()
        self.assertFalse(po.approval_required)
        with self.assertRaises(UserError):
            po.action_send_for_approval()
        po.button_confirm()
        self.assertEqual(po.state, "purchase")

    def test_company_second_approval(self):
        self.company.purchase_approve_active = True
        po = self._make_po()
        self.assertTrue(po.approval_required)
        po.action_send_for_approval()
        self.assertEqual(po.state, "to approve")
        self.assertFalse(po.approval_required)
        po.with_user(self.env.ref("base.user_admin")).button_approve()
        self.assertEqual(po.state, "approved")

    def test_odoo_double_validation(self):
        # Con la doble validación de Odoo, este módulo exige el paso por
        # "Aprobado" en todas las órdenes (ver _requires_second_approval).
        self.company.po_double_validation = "two_step"
        self.company.po_double_validation_amount = 500
        small = self._make_po(price=100)
        self.assertTrue(small.approval_required)
        small.action_send_for_approval()
        self.assertEqual(small.state, "to approve")
