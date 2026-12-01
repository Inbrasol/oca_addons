# © 2010-2012 Andy Lu <andy.lu@elico-corp.com> (Elico Corp)
# © 2013 Agile Business Group sagl (<http://www.agilebg.com>)
# © 2017 valentin vinagre  <valentin.vinagre@qubiq.es> (QubiQ)
# © 2020 Manuel Regidor  <manuel.regidor@sygel.es>
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl)

from odoo import api, fields, models


class SaleOrder(models.Model):
    _inherit = "sale.order"

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            # The web form never sends the name (readonly); other callers may
            # send the core default "New".
            if vals.get("name", self.env._("New")) == self.env._("New"):
                if self.is_using_quotation_number(vals):
                    company_id = vals.get("company_id", self.env.company.id)
                    sequence = (
                        self.with_company(company_id)
                        .env["ir.sequence"]
                        .next_by_code("sale.quotation")
                    )
                    if sequence:
                        vals["name"] = sequence
        return super().create(vals_list)

    @api.model
    def is_using_quotation_number(self, vals):
        company = False
        if vals.get("company_id"):
            company = self.env["res.company"].browse(vals.get("company_id"))
        else:
            company = self.env.company
        return not company.keep_name_so

    def copy(self, default=None):
        self.ensure_one()
        if default is None:
            default = {}
        if self.origin and self.origin != "":
            default["origin"] = self.origin + ", " + self.name
        else:
            default["origin"] = self.name
        return super().copy(default)

    def _get_quotation_sequence(self):
        """Quotation sequence used for this order's company (same lookup as
        ``next_by_code``: company sequence first, then the shared one)."""
        self.ensure_one()
        return (
            self.env["ir.sequence"]
            .sudo()
            .search(
                [
                    ("code", "=", "sale.quotation"),
                    ("company_id", "in", [self.company_id.id, False]),
                ],
                order="company_id",
                limit=1,
            )
        )

    def _has_quotation_number(self):
        """True when the order still carries a quotation number."""
        self.ensure_one()
        sequence = self._get_quotation_sequence()
        if not sequence:
            return False
        date = fields.Datetime.to_datetime(self.create_date or self.date_order)
        prefix, __ = sequence._get_prefix_suffix(date=date, date_range=date)
        # Without a prefix there is no way to tell quotation and order numbers apart.
        return bool(prefix) and (self.name or "").startswith(prefix)

    def _get_confirmed_order_name(self):
        """Number of the confirmed order: the sale type's sequence when it has
        one (sale_order_type), otherwise the standard order sequence."""
        self.ensure_one()
        type_sequence = "type_id" in self._fields and self.type_id.sequence_id
        if type_sequence:
            return type_sequence.sudo().next_by_id()
        return (
            self.with_company(self.company_id)
            .env["ir.sequence"]
            .next_by_code("sale.order")
        )

    def _quotation_number_ready_to_confirm(self):
        """Approval flows (e.g. sale_order_approval_flow) send the quotation to
        approval instead of confirming it: keep its number until then."""
        self.ensure_one()
        return not ("approval_required" in self._fields and self.approval_required)

    def action_confirm(self):
        for order in self:
            if order.state not in ("draft", "sent") or order.company_id.keep_name_so:
                continue
            if not order._has_quotation_number():
                continue
            if not order._quotation_number_ready_to_confirm():
                continue
            if order.origin:
                quotation = order.origin + ", " + order.name
            else:
                quotation = order.name
            name = order._get_confirmed_order_name()
            if name:
                order.write({"origin": quotation, "name": name})
        return super().action_confirm()
