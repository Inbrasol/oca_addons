# Copyright 2020 ForgeFlow S.L. (https://forgeflow.com)
# License LGPL-3.0 or later (http://www.gnu.org/licenses/lgpl).

from odoo import fields, models, api


class MaintenanceEquipmentSoftwareLine(models.Model):
    _name = "maintenance.equipment.software.line"
    _description = "Maintenance Equipment Software Assignment"
    _order = "software_id, start_date desc"
    _rec_name = "display_name"

    # Relaciones principales
    software_id = fields.Many2one(
        'maintenance.equipment.software', 
        string='Software', 
        required=True,
        ondelete='cascade'
    )
    equipment_id = fields.Many2one(
        'maintenance.equipment', 
        string='Equipment', 
        required=True,
        ondelete='cascade'
    )
    
    # Fechas de asignación
    start_date = fields.Date('Installation Date', default=fields.Date.today)
    end_date = fields.Date('Uninstallation Date')
    
    # Información de licencia específica
    license_id = fields.Many2one(
        'maintenance.software.license', 
        string='License Used',
        domain="[('software_id', '=', software_id)]"
    )
    
    # Estado de la instalación
    state = fields.Selection([
        ('installed', 'Installed'),
        ('pending', 'Pending Installation'),
        ('uninstalled', 'Uninstalled'),
        ('error', 'Installation Error')
    ], default='installed', string='Installation Status')
    
    # Información adicional
    installation_path = fields.Char('Installation Path')
    version_installed = fields.Char('Installed Version')
    notes = fields.Text('Installation Notes')
    sequence = fields.Integer(default=10)
    
    # Campos computados
    display_name = fields.Char('Display Name', compute='_compute_display_name', store=True)
    is_active = fields.Boolean('Is Active', compute='_compute_is_active', store=True)
    
    @api.depends('software_id', 'equipment_id', 'start_date', 'end_date')
    def _compute_display_name(self):
        for record in self:
            if record.software_id and record.equipment_id:
                date_info = f" (from {record.start_date})" if record.start_date else ""
                record.display_name = f"{record.software_id.name} → {record.equipment_id.name}{date_info}"
            else:
                record.display_name = "New Assignment"
    
    @api.depends('end_date')
    def _compute_is_active(self):
        today = fields.Date.today()
        for record in self:
            record.is_active = not record.end_date or record.end_date >= today
    
    @api.model
    def create(self, vals):
        """Override create to assign license automatically"""
        line = super().create(vals)
        if line.software_id and line.equipment_id and not line.license_id:
            # Try to find an available license
            available_license = self.env['maintenance.software.license'].search([
                ('software_id', '=', line.software_id.id),
                ('state', '=', 'available')
            ], limit=1)
            if available_license:
                available_license.assign_to_equipment(line.equipment_id.id)
                line.license_id = available_license.id
        return line
    
    def unlink(self):
        """Override unlink to free up licenses"""
        for line in self:
            if line.license_id:
                line.license_id.unassign_from_equipment()
        return super().unlink()