# Copyright 2026 INBRASOL
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
from odoo import api, fields, models


class ProductPricelistItem(models.Model):
    _inherit = "product.pricelist.item"

    product_uom_id = fields.Many2one(
        "uom.uom",
        string="Unidad de medida",
        help="Si se indica, este item representa el precio para esa unidad de "
        "medida (p. ej. Docena, Caja). El Punto de Venta lo ofrece como "
        "'precio por unidad de medida' en el selector de la línea. Estos "
        "items NO intervienen en el cálculo automático de precio por unidad "
        "base (Ventas y POS estándar): solo aplican cuando el vendedor elige "
        "esa unidad de medida.",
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
        producto son precios 'manuales' por UdM (docena, caja...): se excluyen
        del cálculo automático de precio por unidad base para no distorsionar
        Ventas ni el precio base del POS. Se aplican solo cuando el usuario
        selecciona esa UdM en la línea del POS.

        En cambio, un item cuya UdM ES la unidad base del producto es una escala
        de precio por cantidad normal (p. ej. 50 uds → 0.26): debe participar en
        el cálculo automático como cualquier item nativo."""
        if self.product_uom_id and self.product_uom_id != product.uom_id:
            return False
        return super()._is_applicable_for(product, qty_in_product_uom)
