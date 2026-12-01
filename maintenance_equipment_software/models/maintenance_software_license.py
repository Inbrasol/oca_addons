# Copyright 2020 ForgeFlow S.L. (https://forgeflow.com)
# License LGPL-3.0 or later (http://www.gnu.org/licenses/lgpl).

from odoo import fields, models, api
from odoo.exceptions import AccessError


class MaintenanceSoftwareLicense(models.Model):
    _name = "maintenance.software.license"
    _description = "Software License"
    _rec_name = "license_key_masked"
    _order = "software_id, state"

    software_id = fields.Many2one(
        'maintenance.equipment.software', 
        string='Software', 
        required=True, 
        ondelete='cascade'
    )
    license_key = fields.Char('License Key', required=True)
    license_key_masked = fields.Char(
        'License Key (Masked)', 
        compute='_compute_masked_key', 
        store=True
    )
    activation_key = fields.Char('Activation Key')
    serial_number = fields.Char('Serial Number')
    
    # Configuración de instalaciones
    max_installations = fields.Integer('Max Installations', default=1)
    current_installations = fields.Integer(
        'Current Installations', 
        compute='_compute_installations'
    )
    
    # Relaciones con equipos
    equipment_id = fields.Many2one(
        'maintenance.equipment', 
        string='Assigned Equipment'
    )
    
    # Estado de la licencia
    state = fields.Selection([
        ('available', 'Available'),
        ('assigned', 'Assigned'),
        ('expired', 'Expired'),
        ('revoked', 'Revoked')
    ], default='available', string='Status')
    
    # Fechas importantes
    purchase_date = fields.Date('Purchase Date')
    activation_date = fields.Date('Activation Date')
    expiry_date = fields.Date('Expiry Date')
    
    # Información adicional
    notes = fields.Text('Notes')
    cost = fields.Float('License Cost')
    vendor_id = fields.Many2one('res.partner', string='Vendor')
    
    @api.depends('license_key')
    def _compute_masked_key(self):
        """Mask license key for security - show only first 4 and last 4 characters"""
        for record in self:
            if record.license_key and len(record.license_key) > 8:
                visible_start = record.license_key[:4]
                visible_end = record.license_key[-4:]
                masked_middle = '*' * (len(record.license_key) - 8)
                record.license_key_masked = f"{visible_start}{masked_middle}{visible_end}"
            else:
                record.license_key_masked = record.license_key or ''
    
    @api.depends('equipment_id')
    def _compute_installations(self):
        """Count current installations"""
        for record in self:
            record.current_installations = 1 if record.equipment_id else 0
    
    @api.model
    def read(self, fields=None, load='_classic_read'):
        """Override read to hide license_key from non-authorized users"""
        # Check if user has permission to see full license keys
        if not self.env.user.has_group('maintenance_equipment_software.group_license_manager'):
            if fields and 'license_key' in fields:
                # Remove license_key from fields and ensure masked version is included
                fields = [f for f in fields if f != 'license_key']
                if 'license_key_masked' not in fields:
                    fields.append('license_key_masked')
        return super().read(fields, load)
    
    def assign_to_equipment(self, equipment_id):
        """Assign license to equipment"""
        self.ensure_one()
        if self.state != 'available':
            raise AccessError("License is not available for assignment")
        
        if self.current_installations >= self.max_installations:
            raise AccessError("Maximum installations reached for this license")
        
        self.write({
            'equipment_id': equipment_id,
            'state': 'assigned',
            'activation_date': fields.Date.today()
        })
    
    def unassign_from_equipment(self):
        """Unassign license from equipment"""
        self.ensure_one()
        self.write({
            'equipment_id': False,
            'state': 'available'
        })
    
    def _compute_display_name(self):
        for record in self:
            record.display_name = f"{record.software_id.name} - {record.license_key_masked}"