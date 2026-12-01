# Copyright 2004 Tiny SPRL
# Copyright 2016 Sodexis
# Copyright 2018 Eficent Business and IT Consulting Services S.L.
#   (http://www.eficent.com)
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class Company(models.Model):
    _inherit = "res.company"

    use_parent_categories_to_determine_prefix = fields.Boolean(
        string="Use parent categories to determine the prefix",
        help="Use parent categories to determine the prefix "
        "if the category has no settings for the prefix.",
    )
    default_product_sequence_id = fields.Many2one(
        comodel_name="ir.sequence",
        string="Default Product Sequence",
        domain="[('code', '=like', 'product.product%')]",
        help="Sequence used to generate the internal reference when a product "
        "is created without a category (or the category chain has no sequence). "
        "If empty, the built-in 'PR/' sequence is used.",
    )
