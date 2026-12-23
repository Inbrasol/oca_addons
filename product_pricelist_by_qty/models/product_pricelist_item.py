# Copyright 2026 INBRASOL
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
from odoo import api, fields, models


class ProductPricelistItem(models.Model):
    _inherit = "product.pricelist.item"

    product_uom_id = fields.Many2one(
        "uom.uom",
        string="Unidad de medida",
        help="Vacío: el precio es por la unidad base del producto y se convierte "
        "a la unidad en que se venda.\n"
        "Con una unidad distinta de la base (Docena, Caja...): la regla solo "
        "aplica cuando la línea se vende en esa unidad, y el precio fijo y la "
        "cantidad mínima se expresan en ella. Vale para Ventas y Punto de Venta.",
    )

    # --- Trazabilidad: de dónde salió el item ---
    # Relaciones inversas de los campos 'pricelist_item_id' de la celda de una
    # tarifa y del escalón de una regla. Permiten saber, desde el propio item,
    # quién lo generó (o si es manual, cuando ambas están vacías).
    qty_plan_cell_ids = fields.One2many(
        "product.pricelist.qty.plan.cell",
        "pricelist_item_id",
        string="Celdas de tarifa",
    )
    qty_rule_line_ids = fields.One2many(
        "product.pricelist.qty.rule.line",
        "pricelist_item_id",
        string="Escalones de regla",
    )
    qty_plan_id = fields.Many2one(
        "product.pricelist.qty.plan",
        string="Tarifa por cantidad",
        compute="_compute_qty_origin",
        store=True,
        index=True,
        help="Tarifa por cantidad que generó este item. Vacío si el item se "
        "creó a mano o desde la lista de precios.",
    )
    qty_rule_id = fields.Many2one(
        "product.pricelist.qty.rule",
        string="Regla por fórmula",
        compute="_compute_qty_origin",
        store=True,
        index=True,
        help="Regla por fórmula que generó este item. Vacío si el item se "
        "creó a mano o desde la lista de precios.",
    )

    @api.depends("qty_plan_cell_ids.plan_id", "qty_rule_line_ids.rule_id")
    def _compute_qty_origin(self):
        for item in self:
            item.qty_plan_id = item.qty_plan_cell_ids[:1].plan_id
            item.qty_rule_id = item.qty_rule_line_ids[:1].rule_id

    def _is_applicable_for(self, product, qty_in_product_uom):
        """Los items con una unidad de medida DISTINTA de la unidad base del
        producto (docena, caja...) solo aplican cuando se vende en esa unidad,
        que `product.pricelist._compute_price_rule` deja en el contexto. Sin
        ella (precio por unidad base) se descartan.

        Su `min_quantity` está en la unidad del item, así que se compara con la
        cantidad de la operación y no con la convertida a la unidad base.

        En cambio, un item cuya UdM ES la unidad base del producto es una escala
        de precio por cantidad normal (p. ej. 50 uds → 0.26): participa en el
        cálculo automático como cualquier item nativo."""
        if self.product_uom_id and self.product_uom_id != product.uom_id:
            context = self.env.context
            if context.get("pricelist_by_qty_uom_id") != self.product_uom_id.id:
                return False
            qty_in_product_uom = context.get("pricelist_by_qty_quantity") or 0.0
        return super()._is_applicable_for(product, qty_in_product_uom)

    def _compute_price(self, product, quantity, uom, date, currency=None, **kwargs):
        """El precio fijo de un item por UdM ya está en esa unidad: el core lo
        tomaría como precio de la unidad base y lo multiplicaría por el factor.
        Los demás modos parten del precio base, que el core ya convierte."""
        if self.compute_price == "fixed" and self.product_uom_id and self.product_uom_id == uom:
            return self.fixed_price
        return super()._compute_price(
            product, quantity, uom, date, currency=currency, **kwargs
        )
