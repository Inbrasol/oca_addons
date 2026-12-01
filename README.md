# Módulos OCA (copia congelada) — Inbrasol

Módulos de la Odoo Community Association en la versión exacta que corre en los servidores de Inbrasol, incluidos los parches propios y los portados que aún no existen en la rama 19.0 de OCA. **No actualizar desde OCA a ciegas**: cada módulo se pasa al repo oficial uno a uno, comprobando sus migraciones.

Rama de trabajo: `19.0-dev`. Odoo no recorre subcarpetas: esta carpeta entra tal cual en `addons_path`.

[//]: # (addons)

Módulos disponibles
-------------------
módulo | versión | autor | resumen
--- | --- | --- | ---
[account_commission_oca](account_commission_oca/) | 19.0.1.0.0 | Tecnativa, Odoo Community Association (OCA) | Account commissions OCA
[account_invoice_discount_display_amount](account_invoice_discount_display_amount/) | 19.0.1.0.0 | Sygel,Odoo Community Association (OCA) | Show total discount applied and total without         discount on invoices.
[account_partner_company_group](account_partner_company_group/) | 19.0.1.0.0 | Camptocamp SA, Odoo Community Association (OCA) | Adds the possibility to add a company group to a company
[account_purchase_tag](account_purchase_tag/) | 19.0.1.0.1 | ForgeFlow, Odoo Community Association (OCA), Inbrasol | Allows to add multiple tags to purchase orders and integrates with accounting.
[account_tax_unece](account_tax_unece/) | 19.0.1.1.0 | Akretion,Odoo Community Association (OCA) | UNECE nomenclature for taxes
[announcement](announcement/) | 19.0.1.0.0 | Tecnativa, Odoo Community Association (OCA) | Notify internal users about relevant organization stuff
[auditlog](auditlog/) | 19.0.1.0.1 | ABF OSIELL, Odoo Community Association (OCA) | Registro de auditoría de creación, modificación y borrado de registros por modelo
[base_maintenance](base_maintenance/) | 19.0.1.0.0 | ForgeFlow, Odoo Community Association (OCA) | Base Maintenance
[base_partner_company_group](base_partner_company_group/) | 19.0.1.0.0 | Camptocamp, Odoo Community Association (OCA) | Adds the possibility to add a company group to a company
[base_unece](base_unece/) | 19.0.1.0.0 | Akretion,Odoo Community Association (OCA) | Base module for UNECE code lists
[base_user_role](base_user_role/) | 19.0.1.0.0 | ABF OSIELL, Odoo Community Association (OCA) | User roles
[base_user_role_company](base_user_role_company/) | 19.0.1.0.0 | Open Source Integrators, Odoo Community Association (OCA) | User roles by company
[base_view_inheritance_extension](base_view_inheritance_extension/) | 19.0.1.0.0 | Therp BV,Odoo Community Association (OCA) | Adds more operators for view inheritance
[commission_oca](commission_oca/) | 19.0.1.0.0 | Tecnativa, Odoo Community Association (OCA) | Commissions OCA
[component](component/) | 19.0.1.0.0 | Camptocamp,Odoo Community Association (OCA) | Add capabilities to register and use decoupled components, as an alternative to model classes
[component_event](component_event/) | 19.0.1.0.0 | Camptocamp,Odoo Community Association (OCA) | Eventos entre componentes (base de los conectores)
[connector](connector/) | 19.0.1.0.0 | Camptocamp,Odoo Community Association (OCA) | Framework de conectores con sistemas externos sobre colas de trabajo
[connector_base_product](connector_base_product/) | 19.0.1.0.0 | Openerp Connector Core Editors, Odoo Community Association (OCA) | Base de producto para conectores
[crm_industry](crm_industry/) | 19.0.1.0.0 | Tecnativa, Odoo Community Association (OCA) | Link leads/opportunities to industries
[crm_lead_code](crm_lead_code/) | 19.0.1.0.0 | Tecnativa, AvanzOSC, Odoo Community Association (OCA) | Código secuencial en iniciativas y oportunidades
[crm_lead_currency](crm_lead_currency/) | 19.0.1.0.0 | Camptocamp SA,Odoo Community Association (OCA),Vauxoo | On leads/opportunities, add the amount in the customer's currency.
[crm_lead_stage_code](crm_lead_stage_code/) | 19.0.1.0.0 | Tecnativa, AvanzOSC, Odoo Community Association (OCA) | CRM Stage Code
[crm_lead_vat](crm_lead_vat/) | 19.0.1.0.0 | Antiun Ingeniería S.L., Odoo Community Association (OCA) | Add VAT field to leads
[crm_phonecall](crm_phonecall/) | 19.0.1.0.0 | Odoo S.A., Tecnativa, Odoo Community Association (OCA) | Registro y planificación de llamadas telefónicas en el CRM
[crm_phonecall_planner](crm_phonecall_planner/) | 19.0.1.0.0 | Tecnativa, Odoo Community Association (OCA) | Schedule phone calls according to some criteria
[crm_phonecall_result](crm_phonecall_result/) | 19.0.1.0.0 | Odoo Community Association (OCA) | Adds phone call result tracking and reporting to CRM phonecalls
[crm_phonecall_summary_predefined](crm_phonecall_summary_predefined/) | 19.0.1.0.0 | Tecnativa, Odoo Community Association (OCA) | Allows to choose from a defined summary list
[date_range](date_range/) | 19.0.1.0.0 | ACSONE SA/NV, Odoo Community Association (OCA) | Manage all kind of date range
[endpoint_route_handler](endpoint_route_handler/) | 19.0.1.1.0 | Camptocamp,Odoo Community Association (OCA) | Provide mixin and tool to generate custom endpoints on the fly.
[fastapi](fastapi/) | 19.0.1.0.0 | ACSONE SA/NV,Odoo Community Association (OCA) | Odoo FastAPI endpoint
[mail_composer_cc_bcc](mail_composer_cc_bcc/) | 19.0.1.0.0 | Camptocamp, Odoo Community Association (OCA) | This module enables sending mail to CC and BCC partners in mail composer form.
[mail_composer_cc_bcc_account](mail_composer_cc_bcc_account/) | 19.0.1.0.0 | Camptocamp SA, Odoo Community Association (OCA) | This module enables sending mail to CC and BCC partners for invoices.
[mail_debrand](mail_debrand/) | 19.0.1.0.0 | Tecnativa, ForgeFlow, Onestein, Sodexis, Nexterp Romania,
             Odoo Community Association (OCA) | Remove Odoo branding in sent emails     Removes anchor <a href odoo.com togheder with it's parent     ( for powerd by) form all the templates     removes any 'odoo' that are in tempalte texts > 20characters
[maintenance_account](maintenance_account/) | 19.0.1.0.0 | Tecnativa, Odoo Community Association (OCA) | Maintenance Account
[maintenance_equipment_hierarchy](maintenance_equipment_hierarchy/) | 19.0.1.0.0 | ForgeFlow, Odoo Community Association (OCA) | Manage equipment hierarchy
[maintenance_equipment_software](maintenance_equipment_software/) | 19.0.2.0.0 | ForgeFlow, Odoo Community Association (OCA) | Maintenance Equipment Software Management
[maintenance_equipment_status](maintenance_equipment_status/) | 19.0.1.0.0 | ForgeFlow, Odoo Community Association (OCA) | Maintenance Equipment Status
[maintenance_plan](maintenance_plan/) | 19.0.1.0.0 | Camptocamp SA, ForgeFlow, Odoo Community Association (OCA) | Extends preventive maintenance planning
[maintenance_product](maintenance_product/) | 19.0.1.0.0 | Tecnativa, Odoo Community Association (OCA) | Maintenance Product
[partner_company_type](partner_company_type/) | 19.0.1.0.0 | ACSONE SA/NV,Odoo Community Association (OCA) | Adds a company type to partner that are companies
[partner_contact_birthdate](partner_contact_birthdate/) | 19.0.1.0.0 | Tecnativa, Odoo Community Association (OCA) | Fecha de nacimiento en el contacto
[partner_contact_personal_information_page](partner_contact_personal_information_page/) | 19.0.1.0.0 | Nicolas JEUDY,Odoo Community Association (OCA) | Add a page to contacts form to put personal information
[partner_delivery_zone](partner_delivery_zone/) | 19.0.1.0.0 | Tecnativa, Pesol, Odoo Community Association (OCA) | Enables partner delivery zones for physical products
[partner_stage](partner_stage/) | 19.0.1.0.1 | Open Source Integrators, Odoo Community Association (OCA) | Add lifecycle Stages to Partners
[partner_vat_unique](partner_vat_unique/) | 19.0.1.0.0 | Grant Thornton S.L.P, Odoo Community Association (OCA) | Module to make the VAT number unique for customers and suppliers.
[pos_category_vertical_display](pos_category_vertical_display/) | 19.0.1.0.0 | Antoni Marroig, APSL-Nagarro, Odoo Community Association (OCA) | Categorías de producto en columna vertical en el PDV
[pos_product_display_default_code](pos_product_display_default_code/) | 19.0.1.0.0 | Odoo Community Association (OCA), Akretion, FactorLibre | pos: display product default code before product name
[product_brand](product_brand/) | 19.0.1.0.0 | NetAndCo, Akretion, Prisnet Telecommunications SA, MONK Software, SerpentCS Pvt. Ltd., Tecnativa, Kaushal Prajapati, Odoo Community Association (OCA) | Product Brand Manager
[product_category_code](product_category_code/) | 19.0.1.0.0 | ACSONE SA/NV,Odoo Community Association (OCA) | Allows to define a code on product categories
[product_company_default](product_company_default/) | 19.0.1.0.0 | Quartile Limited, Odoo Community Association (OCA) | Product Company Default
[product_manufacturer](product_manufacturer/) | 19.0.1.0.0 | OpenERP SA, Odoo Community Association (OCA) | Adds manufacturers and attributes on the product view.
[product_pack](product_pack/) | 19.0.1.0.2 | NaN·tic, ADHOC SA, Tecnativa, Odoo Community Association (OCA) | This module allows you to set a product as a Pack
[product_pricelist_by_qty](product_pricelist_by_qty/) | 19.0.1.0.0 | INBRASOL, Odoo Community Association (OCA) | Precios escalonados por cantidad y segmento, configurables por producto en una sola tabla fácil de cargar.
[product_sequence](product_sequence/) | 19.0.1.1.1 | Zikzakmedia SL, Sodexis, Odoo Community Association (OCA) | Referencia interna del producto generada por secuencia
[purchase_order_approved](purchase_order_approved/) | 19.0.1.8.0 | ForgeFlow, ACSONE SA/NV, Odoo Community Association (OCA) | Add a new state 'Approved' in purchase orders.
[purchase_order_type](purchase_order_type/) | 19.0.1.0.0 | Camptocamp, Odoo Community Association (OCA) | Tipos de orden de compra con sus valores por defecto
[purchase_order_type_dashboard](purchase_order_type_dashboard/) | 19.0.1.0.0 | Solvos, Odoo Community Association (OCA) | Tablero de órdenes de compra por tipo
[purchase_tag](purchase_tag/) | 19.0.1.0.1 | ForgeFlow, Odoo Community Association (OCA), Inbrasol | Allows to add multiple tags to purchase orders
[queue_job](queue_job/) | 19.0.2.1.2 | Camptocamp,ACSONE SA/NV,Odoo Community Association (OCA) | Cola de trabajos asíncronos en segundo plano
[report_xlsx](report_xlsx/) | 19.0.1.0.0 | ACSONE SA/NV,Creu Blanca,Odoo Community Association (OCA) | Base module to create xlsx report
[report_xlsx_helper](report_xlsx_helper/) | 19.0.1.0.0 | Noviat, Odoo Community Association (OCA) | Utilidades para reportes Excel (xlsx)
[sale_commission_oca](sale_commission_oca/) | 19.0.1.0.0 | Tecnativa, Odoo Community Association (OCA) | Sales commissions OCA
[sale_commission_pricelist_oca](sale_commission_pricelist_oca/) | 19.0.1.1.0 | Tecnativa, Odoo Community Association (OCA), ArcheTI | Sales commissions by pricelist OCA
[sale_discount_display_amount](sale_discount_display_amount/) | 19.0.1.1.0 | ACSONE SA/NV, Odoo Community Association (OCA) | This addon intends to display the amount of the discount computed on         sale_order_line and sale_order level
[sale_order_line_price_history](sale_order_line_price_history/) | 19.0.1.0.0 | Tecnativa,Odoo Community Association (OCA) | Historial de precios de venta del producto desde la línea del pedido
[sale_order_product_availability_inline](sale_order_product_availability_inline/) | 19.0.1.0.0 | Tecnativa, Odoo Community Association (OCA) | Show product availability in sales order line product drop-down.
[sale_order_type](sale_order_type/) | 19.0.1.0.1 | Grupo Vermon,AvanzOSC,Tecnativa,Agile Business Group,Niboo,Odoo Community Association (OCA) | Tipos de pedido de venta con sus valores por defecto
[sale_procurement_group_by_line](sale_procurement_group_by_line/) | 19.0.1.0.1 | Camptocamp,ForgeFlow,Serpent Consulting Services Pvt. Ltd.,Odoo Community Association (OCA) | Base module for multiple procurement group by Sale order
[sale_product_pack](sale_product_pack/) | 19.0.1.0.0 | NaN·tic, ADHOC SA, Tecnativa, Odoo Community Association (OCA) | This module allows you to sell product packs
[sale_quotation_number](sale_quotation_number/) | 19.0.1.1.0 | Elico Corp, Agile Business Group, Qubiq, Odoo Community Association (OCA) | Different sequence for sale quotations
[sale_sourced_by_line](sale_sourced_by_line/) | 19.0.1.0.1 | Camptocamp,ForgeFlow,SerpentCS,Info a tout prix,Odoo Community Association (OCA) | Multiple warehouse source locations for Sale order
[sale_stock_product_pack](sale_stock_product_pack/) | 19.0.1.1.0 | Tecnativa, Odoo Community Association (OCA) | Compatibility module for packs that are storable products
[stock_available](stock_available/) | 19.0.1.0.0 | Numérigraphe, Sodexis, Odoo Community Association (OCA) | Cantidad disponible para prometer en el producto
[stock_available_base_exclude_location](stock_available_base_exclude_location/) | 19.0.1.0.0 | ACSONE SA/NV,Odoo Community Association (OCA) | Base module to exclude locations for product available quantities
[stock_available_immediately](stock_available_immediately/) | 19.0.1.0.0 | Camptocamp,Sodexis,Odoo Community Association (OCA),Sergio Díaz | Disponible para prometer sin contar las recepciones planificadas
[stock_available_immediately_exclude_location](stock_available_immediately_exclude_location/) | 19.0.1.0.0 | ACSONE SA/NV,Odoo Community Association (OCA) | Excluye ubicaciones de la cantidad inmediatamente utilizable
[stock_available_location_get_domain](stock_available_location_get_domain/) | 19.0.1.0.0 | ACSONE SA/NV,Odoo Community Association (OCA) | This is a technical helper module in order to reuse the standard         _get_domain_locations() function for locations and not quants
[stock_available_unreserved](stock_available_unreserved/) | 19.0.1.0.1 | ForgeFlow, Odoo Community Association (OCA) | Quantity of stock available for immediate use
[stock_free_quantity](stock_free_quantity/) | 19.0.1.1.0 | Akretion,Odoo Community Association (OCA) | Stock Free Quantity
[stock_no_negative](stock_no_negative/) | 19.0.1.0.2 | Akretion,Odoo Community Association (OCA) | Disallow negative stock levels by default
[stock_picking_auto_create_lot](stock_picking_auto_create_lot/) | 19.0.1.1.1 | ACSONE SA/NV, Tecnativa, Odoo Community Association (OCA) | Auto create lots for incoming pickings
[stock_picking_invoice_link](stock_picking_invoice_link/) | 19.0.2.0.1 | Agile Business Group, Tecnativa, BCIM sprl, Softdil S.L, Odoo Community Association (OCA) | Adds link between pickings and invoices
[stock_picking_product_availability_inline](stock_picking_product_availability_inline/) | 19.0.1.0.0 | Tecnativa, Odoo Community Association (OCA) | Show product availability in product drop-down of picking form view.
[stock_picking_purchase_order_link](stock_picking_purchase_order_link/) | 19.0.1.0.0 | ForgeFlow S.L., Odoo Community Association (OCA) | Link between picking and purchase order
[stock_picking_sale_order_link](stock_picking_sale_order_link/) | 19.0.1.0.0 | Tecnativa, Odoo Community Association (OCA) | Link between picking and sale order
[stock_product_pack](stock_product_pack/) | 19.0.1.1.0 | NaN·tic, ADHOC SA, Tecnativa, Odoo Community Association (OCA) | This module allows you to get the right available quantities of the packs
[stock_request](stock_request/) | 19.0.1.1.0 | ForgeFlow, Odoo Community Association (OCA) | Internal request for stock
[stock_request_bom](stock_request_bom/) | 19.0.1.0.0 | ForgeFlow, Odoo Community Association (OCA) | Stock Request with BOM Integration
[stock_request_direction](stock_request_direction/) | 18.0.1.0.0 | Open Source Integrators, Odoo Community Association (OCA) | From or to your warehouse?
[stock_request_kanban](stock_request_kanban/) | 19.0.1.0.1 | Creu Blanca, ForgeFlow, Odoo Community Association (OCA) | Adds a stock request order, and takes stock requests as lines
[stock_request_mrp](stock_request_mrp/) | 19.0.1.0.0 | ForgeFlow, Odoo Community Association (OCA) | Manufacturing request for stock
[stock_request_purchase](stock_request_purchase/) | 19.0.1.0.0 | ForgeFlow, Odoo Community Association (OCA) | Internal request for stock
[stock_request_tier_validation](stock_request_tier_validation/) | 19.0.1.0.0 | ForgeFlow, Odoo Community Association (OCA) | Extends the functionality of Stock Requests to support a tier validation process.
[stock_return_request](stock_return_request/) | 19.0.1.0.0 | Tecnativa, Odoo Community Association (OCA) | Stock Return Request
[uom_unece](uom_unece/) | 19.0.1.0.0 | Akretion,Odoo Community Association (OCA) | UNECE nomenclature for the units of measure
[website_sale_hide_price](website_sale_hide_price/) | 19.0.1.0.0 | Tecnativa, Odoo Community Association (OCA) | Hide product prices on the shop
