# Copyright 2022 ForgeFlow S.L.
#   (http://www.forgeflow.com)
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).

{
    "name": "Account Purchase Tags",
    "summary": "Allows to add multiple tags to purchase orders and integrates with accounting.",
    "version": "19.0.1.0.1",
    "author": "ForgeFlow, Odoo Community Association (OCA), Inbrasol",
    "website": "https://github.com/OCA/purchase-workflow",
    "category": "Accounting & Finance",
    "depends": ["purchase", "account", "purchase_tag"],
    "data": ["views/account_move_view.xml"],
    "license": "AGPL-3",
    "installable": True,
    "application": False,
}
