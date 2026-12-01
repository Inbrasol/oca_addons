# Copyright 2020 ForgeFlow S.L. (https://forgeflow.com)
# License LGPL-3.0 or later (http://www.gnu.org/licenses/lgpl).

from odoo import fields, models, api, _


class MaintenanceEquipment(models.Model):
    _inherit = "maintenance.equipment"

    # Relaciones con software
    software_line_ids = fields.One2many(
        'maintenance.equipment.software.line', 
        'equipment_id', 
        string='Software Assignments'
    )
    
    # Contadores y campos computados
    software_count = fields.Integer(
        compute="_compute_software_count", 
        string="Number of Software"
    )
    active_software_count = fields.Integer(
        compute="_compute_software_count",
        string="Active Software Count"
    )
    
    # Información adicional
    last_software_update = fields.Datetime(
        'Last Software Update',
        compute='_compute_last_software_update',
        store=True
    )

    @api.depends("software_line_ids")
    def _compute_software_count(self):
        for equipment in self:
            all_software = equipment.software_line_ids
            equipment.software_count = len(all_software)
            # Count only active software (not uninstalled)
            active_software = all_software.filtered(
                lambda l: l.is_active and l.state != 'uninstalled'
            )
            equipment.active_software_count = len(active_software)
    
    @api.depends('software_line_ids.start_date', 'software_line_ids.end_date')
    def _compute_last_software_update(self):
        for equipment in self:
            if equipment.software_line_ids:
                # Get the most recent software assignment date
                dates = []
                for line in equipment.software_line_ids:
                    if line.start_date:
                        dates.append(fields.Datetime.from_string(f"{line.start_date} 00:00:00"))
                    if line.end_date:
                        dates.append(fields.Datetime.from_string(f"{line.end_date} 00:00:00"))
                
                equipment.last_software_update = max(dates) if dates else False
            else:
                equipment.last_software_update = False

    def action_view_software(self):
        """Action to view software assignments"""
        self.ensure_one()
        return {
            "name": _("Software of %(equipment)s", equipment=self.name),
            "type": "ir.actions.act_window",
            "res_model": "maintenance.equipment.software.line",
            "view_mode": "list,form",
            "context": {
                **self.env.context,
                "default_equipment_id": self.id,
                'search_default_active': True
            },
            "domain": [("equipment_id", "=", self.id)],
        }
    
    # Mantener método legacy para compatibilidad
    def preview_software_list(self):
        """Legacy method - use action_view_software instead"""
        return self.action_view_software()
    
    def action_install_software(self):
        """Action to install new software on this equipment"""
        self.ensure_one()
        return {
            'name': _('Install Software on %(equipment)s', equipment=self.name),
            'type': 'ir.actions.act_window',
            'res_model': 'maintenance.equipment.software.line',
            'view_mode': 'form',
            'context': {
                'default_equipment_id': self.id,
                'default_start_date': fields.Date.today(),
                'default_state': 'pending'
            },
            'target': 'new'
        }
    
    def get_software_summary(self):
        """Get a summary of software installed on this equipment"""
        self.ensure_one()
        active_software = self.software_line_ids.filtered(
            lambda l: l.is_active and l.state != 'uninstalled'
        )
        
        summary = {
            'total_software': len(active_software),
            'by_category': {},
            'expired_licenses': 0,
            'trial_software': 0
        }
        
        for line in active_software:
            software = line.software_id
            category = software.category_id.name if software.category_id else 'Uncategorized'
            
            if category not in summary['by_category']:
                summary['by_category'][category] = 0
            summary['by_category'][category] += 1
            
            # Count expired licenses
            if software.expiry_date and software.expiry_date < fields.Date.today():
                summary['expired_licenses'] += 1
            
            # Count trial software
            if software.license_type == 'trial':
                summary['trial_software'] += 1
        
        return summary