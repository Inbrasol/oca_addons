# Copyright 2020 ACSONE SA/NV
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
from odoo import models
from odoo.fields import Domain


class ProductProduct(models.Model):
    _inherit = "product.product"

    def _get_domain_locations_new(self, location_ids):
        """
        This is used to exclude locations if needed
        :param location_ids:
        :param company_id:
        :return:
        """
        (
            domain_quant_loc,
            domain_move_in_loc,
            domain_move_out_loc,
        ) = super()._get_domain_locations_new(
            location_ids=location_ids,
        )
        # Normalize to Domain objects for Odoo 19 compatibility
        domain_quant_loc = Domain(domain_quant_loc)
        domain_move_in_loc = Domain(domain_move_in_loc)
        domain_move_out_loc = Domain(domain_move_out_loc)

        excluded_location_ids = self.env.context.get("excluded_location_ids", [])
        excluded_location_domain = self.env.context.get("excluded_location_domain", [])

        if not excluded_location_ids and not excluded_location_domain:
            return domain_quant_loc, domain_move_in_loc, domain_move_out_loc

        excl_quant = excl_in = excl_out = Domain.TRUE
        if excluded_location_ids:
            excl = Domain([("location_id", "not in", excluded_location_ids.ids)])
            excl_quant = excl_in = excl_out = excl
        if excluded_location_domain:
            excl = Domain(excluded_location_domain)
            excl_quant = excl_quant & excl
            excl_in = excl_in & excl
            excl_out = excl_out & excl

        return (
            excl_quant & domain_quant_loc,
            excl_in & domain_move_in_loc,
            excl_in & domain_move_out_loc,  # preserve original behavior (used excl_in for both)
        )
