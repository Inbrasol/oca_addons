# Copyright 2020 ForgeFlow S.L. (https://forgeflow.com)
# License LGPL-3.0 or later (http://www.gnu.org/licenses/lgpl).

from odoo import fields, models, api, _
from odoo.exceptions import ValidationError


class MaintenanceEquipmentSoftware(models.Model):
    _name = "maintenance.equipment.software"
    _description = "Maintenance Equipment Software"
    _order = "name, version"
    _rec_name = "display_name"

    # Información básica
    active = fields.Boolean(default=True)
    name = fields.Char(string="Software Name", required=True)
    version = fields.Char('Version')
    vendor = fields.Char('Vendor/Publisher')
    display_name = fields.Char('Display Name', compute='_compute_display_name', store=True)
    
    # Categorización
    category_id = fields.Many2one('maintenance.software.category', string='Category')
    
    # Tipo de licencia
    license_type = fields.Selection([
        ('free', 'Free'),
        ('trial', 'Trial'),
        ('subscription', 'Subscription'),
        ('perpetual', 'Perpetual License'),
        ('volume', 'Volume License'),
        ('oem', 'OEM License')
    ], string='License Type', required=True, default='perpetual')
    
    # Gestión de licencias
    license_code_ids = fields.One2many(
        'maintenance.software.license', 
        'software_id', 
        string='License Codes'
    )
    total_licenses = fields.Integer('Total Licenses Available', default=1)
    used_licenses = fields.Integer('Used Licenses', compute='_compute_license_usage')
    available_licenses = fields.Integer('Available Licenses', compute='_compute_license_usage', store=True)
    
    # Información comercial
    serial_no = fields.Char('Serial Number', copy=False)
    cost = fields.Float('Total Cost')
    cost_per_license = fields.Float('Cost per License', compute='_compute_cost_per_license')
    date = fields.Date('Purchase Date')
    vendor_id = fields.Many2one('res.partner', string='Vendor')
    
    # Fechas importantes
    warranty_date = fields.Date('Warranty Expiration Date')
    expiry_date = fields.Date('License Expiry Date')
    support_expiry_date = fields.Date('Support Expiry Date')
    
    # Estado del software
    state = fields.Selection([
        ('active', 'Active'),
        ('trial', 'Trial'),
        ('expired', 'Expired'),
        ('deprecated', 'Deprecated'),
        ('discontinued', 'Discontinued')
    ], default='active', string='Status')
    
    # Relaciones
    equipment_ids = fields.One2many(
        'maintenance.equipment.software.line', 
        'software_id', 
        string='Equipment Assignments'
    )
    equipment_count = fields.Integer(
        'Equipment Count', 
        compute='_compute_equipment_count'
    )
    
    # Campos heredados mejorados
    note = fields.Text(string="Internal Notes")
    description = fields.Text(string="Description")
    owner_user_id = fields.Many2one('res.users', string='Responsible', tracking=True)
    sequence = fields.Integer(default=10)
    
    # Campos de licencia (mantenido para compatibilidad)
    license = fields.Char(string="Legacy License", help="Deprecated field, use License Codes instead")
    
    @api.depends('name', 'version')
    def _compute_display_name(self):
        for record in self:
            if record.version:
                record.display_name = f"{record.name} ({record.version})"
            else:
                record.display_name = record.name or ''
    
    @api.depends('equipment_ids')
    def _compute_equipment_count(self):
        for record in self:
            record.equipment_count = len(record.equipment_ids)
    
    @api.depends('total_licenses', 'equipment_ids')
    def _compute_license_usage(self):
        for record in self:
            # Contar equipos asignados
            used = len(record.equipment_ids.filtered(lambda l: not l.end_date or l.end_date >= fields.Date.today()))
            record.used_licenses = used
            record.available_licenses = max(0, record.total_licenses - used)
    
    @api.depends('cost', 'total_licenses')
    def _compute_cost_per_license(self):
        for record in self:
            if record.total_licenses > 0:
                record.cost_per_license = record.cost / record.total_licenses
            else:
                record.cost_per_license = record.cost
    
    @api.constrains('total_licenses', 'equipment_ids')
    def _check_license_limit(self):
        for record in self:
            if record.license_type not in ['free'] and record.used_licenses > record.total_licenses:
                raise ValidationError(
                    _("Cannot assign more equipment (%d) than available licenses (%d) for %s", 
                      record.used_licenses, record.total_licenses, record.name)
                )
    
    def action_view_equipment(self):
        """Action to view assigned equipment"""
        self.ensure_one()
        return {
            'name': _('Assigned Equipment - %(name)s', name=self.display_name),
            'type': 'ir.actions.act_window',
            'res_model': 'maintenance.equipment.software.line',
            'view_mode': 'list,form',
            'domain': [('software_id', '=', self.id)],
            'context': {
                'default_software_id': self.id,
                'search_default_active': True
            }
        }
    
    def action_view_licenses(self):
        """Action to view license codes"""
        self.ensure_one()
        return {
            'name': _('License Codes - %(name)s', name=self.display_name),
            'type': 'ir.actions.act_window',
            'res_model': 'maintenance.software.license',
            'view_mode': 'list,form',
            'domain': [('software_id', '=', self.id)],
            'context': {
                'default_software_id': self.id
            }
        }