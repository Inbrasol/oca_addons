# Campos de Fabricante en plantilla de producto
from odoo import api, fields, models


class ProductTemplate(models.Model):
    _inherit = "product.template"

    # Solo contactos con etiqueta Fabricante
    manufacturer_id = fields.Many2one(
        comodel_name="res.partner",
        compute="_compute_manufacturer_info",
        inverse="_inverse_manufacturer_info",
        store=True,
        string="Fabricante",
        domain="[('category_id.name', '=', 'Fabricante')]",
    )
    # Solo contactos con etiqueta Titular
    holder_id = fields.Many2one(
        comodel_name="res.partner",
        compute="_compute_manufacturer_info",
        inverse="_inverse_manufacturer_info",
        store=True,
        string="Titular",
        domain="[('category_id.name', '=', 'Titular')]",
    )
    # Categorías permitidas según fabricante seleccionado
    allowed_category_ids = fields.Many2many(
        comodel_name="manufacturer.product.category",
        compute="_compute_allowed_categories",
    )
    manufacturer_category_id = fields.Many2one(
        comodel_name="manufacturer.product.category",
        compute="_compute_manufacturer_info",
        inverse="_inverse_manufacturer_info",
        store=True,
        string="Categoría de Fabricante",
    )
    manufacturer_classification_id = fields.Many2one(
        comodel_name="manufacturer.product.classification",
        compute="_compute_manufacturer_info",
        inverse="_inverse_manufacturer_info",
        store=True,
        string="Clasificación de Producto del Fabricante",
    )
    manufacturer_pname = fields.Char(
        compute="_compute_manufacturer_info",
        inverse="_inverse_manufacturer_info",
        store=True,
        string="Nombre de Producto del Fabricante",
    )
    manufacturer_pref = fields.Char(
        compute="_compute_manufacturer_info",
        inverse="_inverse_manufacturer_info",
        store=True,
        string="Código de Producto del Fabricante",
    )
    manufacturer_purl = fields.Char(
        compute="_compute_manufacturer_info",
        inverse="_inverse_manufacturer_info",
        store=True,
        string="URL de Producto del Fabricante",
    )

    # Campos relacionados para jerarquía de categoría de producto
    parent_categ_id = fields.Many2one(
        comodel_name="product.category",
        related="categ_id.parent_id",
        string="Categoría",
        store=True,
        readonly=True,
    )
    main_categ_id = fields.Many2one(
        comodel_name="product.category",
        related="categ_id.parent_id.parent_id",
        string="Clase",
        store=True,
        readonly=True,
    )

    @api.depends("manufacturer_id")
    def _compute_allowed_categories(self):
        """Categorías del fabricante seleccionado"""
        for record in self:
            if record.manufacturer_id:
                record.allowed_category_ids = self.env[
                    "manufacturer.product.category"
                ].search([("partner_id", "=", record.manufacturer_id.id)])
            else:
                record.allowed_category_ids = self.env["manufacturer.product.category"]

    @api.depends(
        "product_variant_ids",
        "product_variant_ids.manufacturer_category_id",
        "product_variant_ids.manufacturer_classification_id",
        "product_variant_ids.manufacturer_id",
        "product_variant_ids.holder_id",
        "product_variant_ids.manufacturer_pname",
        "product_variant_ids.manufacturer_pref",
        "product_variant_ids.manufacturer_purl",
    )
    def _compute_manufacturer_info(self):
        unique_variants = self.filtered(
            lambda template: len(template.product_variant_ids) == 1
        )
        for template in unique_variants:
            product_variant = template.product_variant_ids
            template.update(
                {
                    "manufacturer_category_id": product_variant.manufacturer_category_id.id,
                    "manufacturer_classification_id": product_variant.manufacturer_classification_id.id,
                    "manufacturer_id": product_variant.manufacturer_id.id,
                    "holder_id": product_variant.holder_id.id,
                    "manufacturer_pname": product_variant.manufacturer_pname,
                    "manufacturer_pref": product_variant.manufacturer_pref,
                    "manufacturer_purl": product_variant.manufacturer_purl,
                }
            )
        (self - unique_variants).update(
            {
                "manufacturer_category_id": False,
                "manufacturer_classification_id": False,
                "manufacturer_id": False,
                "holder_id": False,
                "manufacturer_pname": False,
                "manufacturer_pref": False,
                "manufacturer_purl": False,
            }
        )

    def _inverse_manufacturer_info(self):
        for template in self:
            if len(template.product_variant_ids) == 1:
                template.product_variant_ids.update(
                    {
                        "manufacturer_category_id": template.manufacturer_category_id,
                        "manufacturer_classification_id": template.manufacturer_classification_id,
                        "manufacturer_id": template.manufacturer_id,
                        "holder_id": template.holder_id,
                        "manufacturer_pname": template.manufacturer_pname,
                        "manufacturer_pref": template.manufacturer_pref,
                        "manufacturer_purl": template.manufacturer_purl,
                    }
                )

    @api.onchange("manufacturer_id")
    def _onchange_manufacturer_id(self):
        """Limpia categoría al cambiar fabricante"""
        self.manufacturer_category_id = False

    def _get_related_fields_variant_template(self):
        res = super()._get_related_fields_variant_template()
        res.extend(
            [
                "manufacturer_category_id",
                "manufacturer_classification_id",
                "manufacturer_id",
                "holder_id",
                "manufacturer_pname",
                "manufacturer_pref",
                "manufacturer_purl",
            ]
        )
        return res
