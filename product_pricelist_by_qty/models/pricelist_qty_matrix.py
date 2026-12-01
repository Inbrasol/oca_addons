# Copyright 2026 INBRASOL
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
from odoo import _, api, fields, models


class ProductPricelistQtyMatrix(models.Model):
    """Modelo de reporte (se reconstruye bajo demanda) que materializa, por
    lista de precios, el precio resuelto de cada producto en cada rango de
    cantidad. Pensado para verse como tabla/pivot: productos en filas,
    rangos en columnas, precio en las celdas."""

    _name = "product.pricelist.qty.matrix"
    _description = "Matriz de precios por cantidad"
    _order = "pricelist_id, product_id, min_qty"
    _rec_name = "product_id"

    pricelist_id = fields.Many2one(
        "product.pricelist",
        string="Lista de precios",
        required=True,
        ondelete="cascade",
        index=True,
    )
    product_id = fields.Many2one(
        "product.product",
        string="Producto",
        required=True,
        ondelete="cascade",
        index=True,
    )
    product_tmpl_id = fields.Many2one(
        related="product_id.product_tmpl_id", store=True
    )
    categ_id = fields.Many2one(related="product_id.categ_id", store=True)
    default_code = fields.Char(related="product_id.default_code", store=True)
    min_qty = fields.Float(
        string="Cantidad mínima", digits="Product Unit of Measure"
    )
    price = fields.Monetary(
        string="Precio", currency_field="currency_id", aggregator="avg"
    )
    currency_id = fields.Many2one(
        related="pricelist_id.currency_id", store=True
    )

    @api.model
    def _collect_products(self, pricelist):
        """Productos afectados por los items de la lista (producto, variante o
        categoría). Se omite la regla global para no traer todo el catálogo."""
        Product = self.env["product.product"]
        products = Product.browse()
        for item in pricelist.item_ids:
            if item.applied_on == "0_product_variant" and item.product_id:
                products |= item.product_id
            elif item.applied_on == "1_product" and item.product_tmpl_id:
                products |= item.product_tmpl_id.product_variant_ids
            elif item.applied_on == "2_product_category" and item.categ_id:
                products |= Product.search(
                    [("categ_id", "child_of", item.categ_id.id)]
                )
        return products.filtered("active")

    @api.model
    def _rebuild_for_pricelist(self, pricelist):
        pricelist.ensure_one()
        self.search([("pricelist_id", "=", pricelist.id)]).unlink()
        thresholds = sorted({item.min_quantity or 0.0 for item in pricelist.item_ids})
        products = self._collect_products(pricelist)
        if not thresholds or not products:
            return
        vals_list = []
        for qty in thresholds:
            eval_qty = qty if qty > 0 else 1.0
            prices = pricelist._get_products_price(products, eval_qty)
            for product in products:
                vals_list.append(
                    {
                        "pricelist_id": pricelist.id,
                        "product_id": product.id,
                        "min_qty": qty,
                        "price": prices.get(product.id, 0.0),
                    }
                )
        self.create(vals_list)


class ProductPricelist(models.Model):
    _inherit = "product.pricelist"

    def action_open_qty_matrix(self):
        self.ensure_one()
        self.env["product.pricelist.qty.matrix"]._rebuild_for_pricelist(self)
        action = self.env["ir.actions.actions"]._for_xml_id(
            "product_pricelist_by_qty.action_pricelist_qty_matrix"
        )
        action["domain"] = [("pricelist_id", "=", self.id)]
        action["display_name"] = _("Precios por cantidad: %s", self.display_name)
        action["context"] = dict(
            self.env.context,
            search_default_pricelist_id=self.id,
            pivot_row_groupby=["product_id"],
            pivot_column_groupby=["min_qty"],
            pivot_measures=["price"],
        )
        return action
