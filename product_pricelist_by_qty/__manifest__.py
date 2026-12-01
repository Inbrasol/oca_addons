# Copyright 2026 INBRASOL
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
{
    "name": "Product Pricelist by Quantity",
    "summary": "Precios escalonados por cantidad y segmento, configurables por "
    "producto en una sola tabla fácil de cargar.",
    "version": "19.0.1.0.0",
    "category": "Sales/Sales",
    "website": "https://github.com/OCA/product-attribute",
    "author": "INBRASOL, Odoo Community Association (OCA)",
    "license": "AGPL-3",
    "application": False,
    "installable": True,
    "depends": ["product", "sale"],
    # openpyxl es opcional: solo se requiere para importar/exportar Excel.
    # Si falta, el resto del módulo funciona y los botones de Excel avisan.
    "data": [
        "security/ir.model.access.csv",
        "views/product_template_views.xml",
        "views/pricelist_qty_plan_views.xml",
        "views/pricelist_qty_rule_views.xml",
        "views/pricelist_qty_matrix_views.xml",
        "views/product_pricelist_item_views.xml",
    ],
}
