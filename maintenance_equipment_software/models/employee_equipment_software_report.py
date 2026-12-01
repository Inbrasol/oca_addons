# Copyright 2020 ForgeFlow S.L. (https://forgeflow.com)
# License LGPL-3.0 or later (http://www.gnu.org/licenses/lgpl).

from odoo import fields, models, tools, api


class EmployeeEquipmentSoftwareReport(models.Model):
    _name = 'employee.equipment.software.report'
    _description = 'Employee Equipment Software Report'
    _auto = False
    _rec_name = 'employee_name'

    # Información del empleado
    employee_id = fields.Many2one('hr.employee', string='Employee', readonly=True)
    employee_name = fields.Char('Employee Name', readonly=True)
    department_id = fields.Many2one('hr.department', string='Department', readonly=True)
    department_name = fields.Char('Department Name', readonly=True)
    job_title = fields.Char('Job Title', readonly=True)
    
    # Información del equipo
    equipment_id = fields.Many2one('maintenance.equipment', string='Equipment', readonly=True)
    equipment_name = fields.Char('Equipment Name', readonly=True)
    equipment_category = fields.Char('Equipment Category', readonly=True)
    equipment_location = fields.Char('Equipment Location', readonly=True)
    
    # Información del software
    software_id = fields.Many2one('maintenance.equipment.software', string='Software', readonly=True)
    software_name = fields.Char('Software Name', readonly=True)
    software_version = fields.Char('Software Version', readonly=True)
    software_category = fields.Char('Software Category', readonly=True)
    
    # Información de licencia
    license_type = fields.Selection([
        ('free', 'Free'),
        ('trial', 'Trial'),
        ('subscription', 'Subscription'),
        ('perpetual', 'Perpetual License'),
        ('volume', 'Volume License'),
        ('oem', 'OEM License')
    ], string='License Type', readonly=True)
    license_expiry = fields.Date('License Expiry', readonly=True)
    
    # Fechas de asignación
    installation_date = fields.Date('Installation Date', readonly=True)
    uninstallation_date = fields.Date('Uninstallation Date', readonly=True)
    
    # Estados
    software_state = fields.Selection([
        ('active', 'Active'),
        ('trial', 'Trial'),
        ('expired', 'Expired'),
        ('deprecated', 'Deprecated'),
        ('discontinued', 'Discontinued')
    ], string='Software Status', readonly=True)
    
    installation_state = fields.Selection([
        ('installed', 'Installed'),
        ('pending', 'Pending Installation'),
        ('uninstalled', 'Uninstalled'),
        ('error', 'Installation Error')
    ], string='Installation Status', readonly=True)
    
    # Campos computados
    is_active_assignment = fields.Boolean('Is Active Assignment', readonly=True)
    days_since_installation = fields.Integer('Days Since Installation', readonly=True)
    license_status = fields.Selection([
        ('valid', 'Valid'),
        ('expiring_soon', 'Expiring Soon'),
        ('expired', 'Expired'),
        ('not_applicable', 'Not Applicable')
    ], string='License Status', readonly=True)

    def init(self):
        """Create the view"""
        tools.drop_view_if_exists(self.env.cr, self._table)
        self.env.cr.execute(f"""
            CREATE OR REPLACE VIEW {self._table} AS (
                SELECT
                    row_number() OVER () AS id,
                    -- Employee information
                    emp.id as employee_id,
                    emp.name as employee_name,
                    ver.department_id,
                    dept.name as department_name,
                    ver.job_title,

                    -- Equipment information
                    eq.id as equipment_id,
                    eq.name as equipment_name,
                    eq_cat.name as equipment_category,
                    NULL as equipment_location,

                    -- Software information
                    sw.id as software_id,
                    sw.name as software_name,
                    sw.version as software_version,
                    sw_cat.name as software_category,
                    sw.license_type,
                    sw.expiry_date as license_expiry,
                    sw.state as software_state,

                    -- Assignment information
                    swl.start_date as installation_date,
                    swl.end_date as uninstallation_date,
                    swl.state as installation_state,

                    -- Computed fields
                    CASE
                        WHEN swl.end_date IS NULL OR swl.end_date >= CURRENT_DATE
                        THEN true
                        ELSE false
                    END as is_active_assignment,

                    CASE
                        WHEN swl.start_date IS NOT NULL
                        THEN CURRENT_DATE - swl.start_date
                        ELSE NULL
                    END as days_since_installation,

                    CASE
                        WHEN sw.license_type = 'free' THEN 'not_applicable'
                        WHEN sw.expiry_date IS NULL THEN 'valid'
                        WHEN sw.expiry_date < CURRENT_DATE THEN 'expired'
                        WHEN sw.expiry_date <= CURRENT_DATE + INTERVAL '30 days' THEN 'expiring_soon'
                        ELSE 'valid'
                    END as license_status

                FROM hr_employee emp
                LEFT JOIN hr_version ver ON ver.id = emp.current_version_id
                LEFT JOIN hr_department dept ON dept.id = ver.department_id
                LEFT JOIN maintenance_equipment eq ON eq.employee_id = emp.id
                LEFT JOIN maintenance_equipment_category eq_cat ON eq_cat.id = eq.category_id
                LEFT JOIN maintenance_equipment_software_line swl ON swl.equipment_id = eq.id
                LEFT JOIN maintenance_equipment_software sw ON sw.id = swl.software_id
                LEFT JOIN maintenance_software_category sw_cat ON sw_cat.id = sw.category_id
                
                WHERE eq.id IS NOT NULL AND sw.id IS NOT NULL
                ORDER BY emp.name, eq.name, sw.name
            )
        """)

    @api.model
    def get_department_summary(self, department_id=None):
        """Get software usage summary by department"""
        domain = []
        if department_id:
            domain = [('department_id', '=', department_id)]
        
        records = self.search(domain)
        summary = {
            'total_assignments': len(records),
            'active_assignments': len(records.filtered('is_active_assignment')),
            'expired_licenses': len(records.filtered(lambda r: r.license_status == 'expired')),
            'expiring_soon': len(records.filtered(lambda r: r.license_status == 'expiring_soon')),
            'by_software_category': {},
            'by_license_type': {},
        }
        
        for record in records:
            # By software category
            cat = record.software_category or 'Uncategorized'
            if cat not in summary['by_software_category']:
                summary['by_software_category'][cat] = 0
            summary['by_software_category'][cat] += 1
            
            # By license type
            license_type = record.license_type or 'unknown'
            if license_type not in summary['by_license_type']:
                summary['by_license_type'][license_type] = 0
            summary['by_license_type'][license_type] += 1
        
        return summary