# Copyright 2026 INBRASOL
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
from odoo import models


class ProductPricelist(models.Model):
    _inherit = "product.pricelist"

    def _compute_price_rule(self, products, quantity, *, uom=None, **kwargs):
        """Propaga la unidad y la cantidad de la operación a la selección de reglas.

        El core llama a `_is_applicable_for(product, qty_in_product_uom)`, que no
        sabe en qué unidad se está vendiendo. Los productos cuya unidad base ya es
        la de la operación no lo necesitan: para ellos no hay reglas "por UdM".
        """
        packed = products.filtered(lambda p: uom and p.uom_id != uom)
        # Se limpia la clave: una lista basada en otra lista llega aquí con el
        # contexto de la primera.
        base_self = self
        if self.env.context.get("pricelist_by_qty_uom_id"):
            base_self = self.with_context(pricelist_by_qty_uom_id=False)
        results = super(ProductPricelist, base_self)._compute_price_rule(
            products - packed, quantity, uom=uom, **kwargs
        )
        if packed:
            packed_self = self.with_context(
                pricelist_by_qty_uom_id=uom.id,
                pricelist_by_qty_quantity=quantity,
            )
            results.update(
                super(ProductPricelist, packed_self)._compute_price_rule(
                    packed, quantity, uom=uom, **kwargs
                )
            )
        return results

    def _get_applicable_rules(self, products, date, **kwargs):
        """A igual destino (variante, producto, categoría...), la regla de la unidad
        vendida va antes que las de la unidad base.

        El core ordena por `min_quantity desc` sin mirar la unidad: un escalón de
        12 unidades le ganaría al precio de 1 Docena.
        """
        rules = super()._get_applicable_rules(products, date, **kwargs)
        uom_id = self.env.context.get("pricelist_by_qty_uom_id")
        if not uom_id:
            return rules
        # `sorted` es estable: dentro de cada grupo se conserva el orden del core.
        return rules.sorted(
            lambda rule: (rule.applied_on, rule.product_uom_id.id != uom_id)
        )
