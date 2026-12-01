# Copyright (C) 2004-2009 Tiny SPRL (<http://tiny.be>).
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
{
    "name": "Product Manufacturer",
    "version": "19.0.1.0.0",
    "summary": "Adds manufacturers and attributes on the product view.",
    "website": "https://github.com/OCA/product-attribute",
    "author": "OpenERP SA, Odoo Community Association (OCA)",
    "license": "AGPL-3",
    "category": "Product",
    "depends": ["product", "stock", "sale", "account"],
    "data": [
        "security/product_manufacturer_security.xml",
        "security/ir.model.access.csv",
        "views/manufacturer_product_category_view.xml",
        "views/manufacturer_product_classification_view.xml",
        "views/product_manufacturer_view.xml",
        "reports/sale_report_view.xml",
        "reports/account_invoice_report_view.xml",
    ],
    "auto_install": False,
    "installable": True,
}
