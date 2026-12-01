# Copyright 2020 ForgeFlow S.L. (https://forgeflow.com)
# License LGPL-3.0 or later (http://www.gnu.org/licenses/lgpl).
{
    "name": "Maintenance Equipment Software Management",
    "version": "19.0.2.0.0",
    "category": "Maintenance",
    "author": "ForgeFlow, Odoo Community Association (OCA)",
    "website": "https://github.com/OCA/maintenance",
    "license": "LGPL-3",
    "depends": ["maintenance", "hr"],
    "data": [
        "security/maintenance_security.xml",
        "security/ir.model.access.csv",
        "data/software_categories_data.xml",
        "views/maintenance_equipment_software_views.xml",
        "views/maintenance_equipment_views.xml",
        "views/maintenance_software_license_views.xml",
        "views/maintenance_software_category_views.xml",
        "report/employee_equipment_software_report_views.xml",
        "report/employee_equipment_software_templates.xml",
    ],
    "demo": [
        "demo/demo_data.xml",
    ],
    "installable": True,
    "auto_install": False,
    "application": False,
}
