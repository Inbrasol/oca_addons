# Copyright 2026 INBRASOL
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
from datetime import datetime, time, timedelta

from odoo import api, fields, models
from odoo.exceptions import UserError


class StockPickingAutoLotWizard(models.TransientModel):
    """One-off lot creation (e.g. the opening stock load).

    Unlike the automatic mode of this module it ignores the "auto create lot"
    flags of the operation type and the product: every tracked line without a
    lot of the selected transfers gets a new lot, kit components included (they
    are ordinary moves once the kit is exploded). Nothing is left configured.
    """

    _name = "stock.picking.auto.lot.wizard"
    _description = "Crear lotes automáticos"

    picking_ids = fields.Many2many("stock.picking", string="Traslados", required=True)
    has_expiration = fields.Boolean(compute="_compute_summary")
    line_count = fields.Integer(string="Líneas sin lote", compute="_compute_summary")
    product_count = fields.Integer(string="Productos", compute="_compute_summary")
    serial_count = fields.Integer(compute="_compute_summary")
    use_product_days = fields.Boolean(
        string="Usar los días de vencimiento del producto",
        default=True,
        help="Si el producto tiene días de vencimiento, el vencimiento es la fecha "
        "del traslado más esos días. Los productos sin días usan la fecha de abajo.",
    )
    expiration_date = fields.Date(
        string="Fecha de vencimiento",
        help="Para los productos con fecha de vencimiento que no tienen días "
        "configurados (o para todos, si no se usan los días del producto).",
    )
    validate = fields.Boolean(
        string="Validar los traslados",
        help="Después de crear los lotes, valida los traslados que queden listos.",
    )

    @api.model
    def default_get(self, fields_list):
        res = super().default_get(fields_list)
        if self.env.context.get("active_model") == "stock.picking" and "picking_ids" in fields_list:
            res["picking_ids"] = [fields.Command.set(self.env.context.get("active_ids", []))]
        return res

    @api.model
    def _lot_uses_expiration(self):
        return "expiration_date" in self.env["stock.lot"]._fields

    def _target_lines(self):
        """Tracked move lines without a lot of the open transfers."""
        self.ensure_one()
        pickings = self.picking_ids.filtered(lambda p: p.state not in ("done", "cancel"))
        return pickings.move_line_ids.filtered(
            lambda ml: ml.product_id.tracking != "none"
            and not ml.lot_id
            and not ml.lot_name
            and ml.quantity
        )

    @api.depends("picking_ids", "use_product_days")
    def _compute_summary(self):
        uses_expiration = self._lot_uses_expiration()
        for wizard in self:
            lines = wizard._target_lines()
            wizard.line_count = len(lines.filtered(lambda ml: ml.product_id.tracking == "lot"))
            wizard.serial_count = len(lines.filtered(lambda ml: ml.product_id.tracking == "serial"))
            wizard.product_count = len(lines.product_id)
            wizard.has_expiration = uses_expiration and any(
                line.product_id.use_expiration_date for line in lines
            )

    def _prepare_pickings(self):
        """Confirm and reserve so every move has its lines."""
        pickings = self.picking_ids.filtered(lambda p: p.state not in ("done", "cancel"))
        pickings.filtered(lambda p: p.state == "draft").action_confirm()
        pickings.move_ids.filtered(
            lambda m: m.state in ("confirmed", "waiting", "partially_available")
        )._action_assign()

    def _expiration_for(self, line):
        """Datetime of expiry for the new lot of `line`, or False."""
        product = line.product_id
        if not self._lot_uses_expiration() or not product.use_expiration_date:
            return False
        if self.use_product_days and product.expiration_time:
            start = line.picking_id.scheduled_date or fields.Datetime.now()
            return start + timedelta(days=product.expiration_time)
        if not self.expiration_date:
            raise UserError(
                self.env._(
                    "«%(product)s» usa fecha de vencimiento y no tiene días "
                    "configurados: indique la fecha de vencimiento.",
                    product=product.display_name,
                )
            )
        return datetime.combine(self.expiration_date, time(12, 0))

    def action_create_lots(self):
        self.ensure_one()
        self._prepare_pickings()
        lines = self._target_lines().filtered(lambda ml: ml.product_id.tracking == "lot")
        if not lines:
            raise UserError(self.env._("No hay líneas con lote pendiente en estos traslados."))
        Lot = self.env["stock.lot"]
        uses_expiration = self._lot_uses_expiration()
        for line in lines:
            vals = {
                "name": line._get_lot_sequence(),
                "product_id": line.product_id.id,
                "company_id": line.company_id.id,
            }
            expiration = self._expiration_for(line)
            if uses_expiration and expiration:
                vals["expiration_date"] = expiration
            line.lot_id = Lot.create(vals)
        message = self.env._("Lotes creados automáticamente (carga única): %s", len(lines))
        for picking in lines.picking_id:
            picking.message_post(body=message)
        if self.validate:
            ready = lines.picking_id.filtered(
                lambda p: p.state == "assigned"
                and not p.move_line_ids.filtered(
                    lambda ml: ml.product_id.tracking != "none" and not ml.lot_id and not ml.lot_name
                )
            )
            if ready:
                return ready.button_validate()
        return {"type": "ir.actions.act_window_close"}
