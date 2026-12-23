# Copyright 2026 INBRASOL
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError


class ProductPricelistQtyRule(models.Model):
    _name = "product.pricelist.qty.rule"
    _description = "Regla de precios por cantidad"
    _order = "pricelist_id, name"

    name = fields.Char(string="Nombre", required=True)
    active = fields.Boolean(default=True)
    pricelist_id = fields.Many2one(
        "product.pricelist",
        string="Lista de precios",
        required=True,
        ondelete="cascade",
        help="Lista de precios nativa donde se generarán los items. "
        "Esta lista se usa tanto en cotizaciones como en Punto de Venta.",
    )
    company_id = fields.Many2one(
        related="pricelist_id.company_id", store=True, readonly=True
    )
    currency_id = fields.Many2one(
        related="pricelist_id.currency_id", store=True, readonly=True
    )

    target_type = fields.Selection(
        [
            ("product", "Producto"),
            ("category", "Categoría de producto"),
        ],
        string="Aplicar a",
        required=True,
        default="product",
    )
    product_tmpl_id = fields.Many2one(
        "product.template", string="Producto", ondelete="cascade"
    )
    categ_id = fields.Many2one(
        "product.category", string="Categoría", ondelete="cascade"
    )
    allowed_uom_ids = fields.Many2many(
        "uom.uom", string="UdM permitidas", compute="_compute_allowed_uom_ids"
    )

    @api.depends("product_tmpl_id")
    def _compute_allowed_uom_ids(self):
        all_uoms = self.env["uom.uom"].search([])
        for rule in self:
            if rule.product_tmpl_id:
                rule.allowed_uom_ids = (
                    rule.product_tmpl_id.uom_id | rule.product_tmpl_id.uom_ids
                )
            else:
                rule.allowed_uom_ids = all_uoms

    # Base de cálculo para los modos factor / descuento (no aplica a precio fijo)
    base = fields.Selection(
        [
            ("list_price", "Precio de venta"),
            ("standard_price", "Costo"),
            ("pricelist", "Otra lista de precios"),
        ],
        string="Calculado sobre",
        default="list_price",
        required=True,
        help="Precio base para los escalones de tipo Factor o Descuento.",
    )
    base_pricelist_id = fields.Many2one(
        "product.pricelist", string="Otra lista de precios"
    )

    line_ids = fields.One2many(
        "product.pricelist.qty.rule.line", "rule_id", string="Escalones", copy=True
    )
    item_count = fields.Integer(
        string="Items generados", compute="_compute_item_count"
    )

    @api.depends("line_ids.pricelist_item_id")
    def _compute_item_count(self):
        for rule in self:
            rule.item_count = len(rule.line_ids.pricelist_item_id)

    @api.constrains("target_type", "product_tmpl_id", "categ_id")
    def _check_target(self):
        for rule in self:
            if rule.target_type == "product" and not rule.product_tmpl_id:
                raise ValidationError(
                    _("Debes indicar un producto en la regla '%s'.", rule.name)
                )
            if rule.target_type == "category" and not rule.categ_id:
                raise ValidationError(
                    _("Debes indicar una categoría en la regla '%s'.", rule.name)
                )

    @api.onchange("target_type")
    def _onchange_target_type(self):
        if self.target_type == "product":
            self.categ_id = False
        else:
            self.product_tmpl_id = False

    def _prepare_item_vals(self, line):
        """Construye los valores del product.pricelist.item para un escalón."""
        self.ensure_one()
        vals = {
            "pricelist_id": self.pricelist_id.id,
            "min_quantity": line.min_qty,
            "product_uom_id": line.product_uom_id.id,
        }
        if self.target_type == "product":
            vals.update(
                applied_on="1_product",
                product_tmpl_id=self.product_tmpl_id.id,
                product_id=False,
                categ_id=False,
            )
        else:
            vals.update(
                applied_on="2_product_category",
                categ_id=self.categ_id.id,
                product_tmpl_id=False,
                product_id=False,
            )
        if line.compute_mode == "fixed":
            vals.update(
                compute_price="fixed",
                fixed_price=line.fixed_price,
                base="list_price",
                base_pricelist_id=False,
                price_discount=0.0,
                price_surcharge=0.0,
            )
        else:
            if line.compute_mode == "factor":
                discount = (1.0 - line.factor) * 100.0
            else:  # discount
                discount = line.discount
            if self.base == "pricelist" and not self.base_pricelist_id:
                raise UserError(
                    _(
                        "La regla '%s' usa 'Otra lista de precios' como base "
                        "pero no se ha indicado cuál.",
                        self.name,
                    )
                )
            vals.update(
                compute_price="formula",
                base=self.base,
                base_pricelist_id=self.base_pricelist_id.id
                if self.base == "pricelist"
                else False,
                price_discount=round(discount, 2),
                fixed_price=0.0,
                price_surcharge=0.0,
            )
        return vals

    def action_generate_items(self):
        """Crea o actualiza los items nativos de la lista de precios a partir
        de los escalones definidos."""
        Item = self.env["product.pricelist.item"]
        for rule in self:
            rule._check_target()
            if not rule.line_ids:
                raise UserError(
                    _("La regla '%s' no tiene escalones para generar.", rule.name)
                )
            for line in rule.line_ids:
                vals = rule._prepare_item_vals(line)
                if line.pricelist_item_id:
                    line.pricelist_item_id.write(vals)
                else:
                    line.pricelist_item_id = Item.create(vals)
        return True

    def action_view_items(self):
        self.ensure_one()
        items = self.line_ids.pricelist_item_id
        return {
            "name": _("Items de tarifa generados"),
            "type": "ir.actions.act_window",
            "res_model": "product.pricelist.item",
            "view_mode": "list,form",
            "domain": [("id", "in", items.ids)],
        }

    def unlink(self):
        # Al eliminar la regla, eliminamos también los items que generó.
        self.line_ids.pricelist_item_id.unlink()
        return super().unlink()


class ProductPricelistQtyRuleLine(models.Model):
    _name = "product.pricelist.qty.rule.line"
    _description = "Escalón de precio por cantidad"
    _order = "min_qty"

    rule_id = fields.Many2one(
        "product.pricelist.qty.rule",
        string="Regla",
        required=True,
        ondelete="cascade",
    )
    currency_id = fields.Many2one(
        related="rule_id.currency_id", readonly=True
    )
    allowed_uom_ids = fields.Many2many(
        related="rule_id.allowed_uom_ids", string="UdM permitidas", readonly=True
    )
    product_uom_id = fields.Many2one(
        "uom.uom",
        string="Unidad de medida",
        help="Opcional. Si se indica, el precio de este escalón corresponde a "
        "esa unidad de medida (Docena, Caja, ...) y aplica al vender en ella, en "
        "Ventas y Punto de Venta. Déjalo vacío para un precio por la unidad base.",
    )
    min_qty = fields.Float(
        string="Cantidad mínima",
        digits="Product Unit of Measure",
        default=1,
        required=True,
        help="El precio aplica cuando la cantidad vendida es mayor o igual "
        "a este valor.",
    )
    compute_mode = fields.Selection(
        [
            ("fixed", "Precio fijo"),
            ("factor", "Factor"),
            ("discount", "Descuento %"),
        ],
        string="Tipo",
        default="fixed",
        required=True,
    )
    fixed_price = fields.Monetary(
        string="Precio fijo", currency_field="currency_id"
    )
    factor = fields.Float(
        string="Factor",
        default=1.0,
        digits=(16, 4),
        help="Multiplicador sobre el precio base (p. ej. 0.90 = -10%).",
    )
    discount = fields.Float(
        string="Descuento %",
        help="Porcentaje de descuento sobre el precio base.",
    )
    pricelist_item_id = fields.Many2one(
        "product.pricelist.item",
        string="Item generado",
        readonly=True,
        copy=False,
    )

    def unlink(self):
        self.pricelist_item_id.unlink()
        return super().unlink()
