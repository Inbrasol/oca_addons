# Copyright 2020 ForgeFlow S.L. (https://forgeflow.com)
# License LGPL-3.0 or later (http://www.gnu.org/licenses/lgpl).

from odoo import fields, models


class MaintenanceSoftwareCategory(models.Model):
    _name = "maintenance.software.category"
    _description = "Software Category"
    _order = "name"

    name = fields.Char("Category Name", required=True, translate=True)
    description = fields.Text("Description", translate=True)
    color = fields.Integer("Color", default=0)
    active = fields.Boolean(default=True)
    
    # Contadores
    software_count = fields.Integer(
        "Software Count", 
        compute="_compute_software_count",
        store=False
    )
    
    def _compute_software_count(self):
        for category in self:
            category.software_count = self.env['maintenance.equipment.software'].search_count([
                ('category_id', '=', category.id)
            ])

    def action_view_software(self):
        self.ensure_one()
        return {
            'name': 'Software',
            'type': 'ir.actions.act_window',
            'view_mode': 'list,form',
            'res_model': 'maintenance.equipment.software',
            'domain': [('category_id', '=', self.id)],
            'context': {'default_category_id': self.id},
        }