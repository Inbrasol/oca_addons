# Maintenance Equipment Software Management

## 📋 Descripción

Módulo avanzado para la gestión integral de software en equipos de mantenimiento. Permite llevar un control detallado de licencias de software, asignaciones a equipos, y generar reportes completos de uso por empleado.

## ✨ Características Principales

### 🔐 Gestión Segura de Licencias
- **Códigos protegidos**: Solo usuarios autorizados pueden ver códigos completos
- **Enmascaramiento automático**: Protección de información sensible
- **Control de instalaciones**: Límites por licencia
- **Estados de licencia**: Disponible, Asignada, Expirada, Revocada

### 📊 Seguimiento Completo
- **Trazabilidad total**: Empleado → Equipo → Software → Licencia
- **Contadores automáticos**: Licencias usadas/disponibles
- **Alertas de vencimiento**: Notificaciones automáticas
- **Estados de instalación**: Instalado, Pendiente, Error

### 📈 Reportes y Análisis
- **Reporte por empleado**: Qué software tiene cada persona
- **Vista departamental**: Distribución organizacional
- **Análisis de licencias**: Uso, vencimientos, costos
- **Exportación PDF**: Reportes formateados

### 🏷️ Organización Inteligente
- **Categorías de software**: Clasificación automática
- **Tipos de licencia**: Free, Trial, Subscription, Perpetual, Volume
- **Información comercial**: Costos, proveedores, fechas

## 🚀 Instalación

1. Colocar el módulo en la carpeta de addons de Odoo
2. Actualizar la lista de módulos
3. Instalar "Maintenance Equipment Software Management"
4. Configurar grupos de usuarios según necesidades

## 👥 Grupos de Usuario

### License Manager
- Acceso completo a códigos de licencia
- Gestión de licencias y asignaciones
- Reportes administrativos

### Software User  
- Vista de asignaciones (códigos enmascarados)
- Consulta de software instalado
- Reportes básicos

## 📝 Uso Básico

### 1. Configurar Categorías
```
Mantenimiento → Software Categories
```
- Crear categorías (OS, Office, Development, etc.)
- Asignar colores para identificación visual

### 2. Registrar Software
```
Mantenimiento → Software
```
- Nombre y versión del software
- Tipo de licencia y cantidad total
- Fechas de compra y vencimiento
- Información del proveedor

### 3. Gestionar Licencias
```
Mantenimiento → Software Licenses
```
- Códigos de licencia seguros
- Asignación a equipos específicos
- Control de instalaciones máximas

### 4. Asignar a Equipos
```
Desde Software → Pestaña "Equipment Assignments"
Desde Equipo → Botón "Software"
```
- Instalación/desinstalación
- Fechas de asignación
- Estados de instalación

### 5. Generar Reportes
```
Mantenimiento → Employee Software Report
```
- Filtrar por departamento, empleado, software
- Exportar a PDF
- Análisis estadístico

## 🔧 Configuración Avanzada

### Permisos de Seguridad
```python
# En ir.config_parameter
software.license.show_full_keys = True/False
software.auto_assign_licenses = True/False
```

### Automatizaciones
- Asignación automática de licencias disponibles
- Cálculo automático de contadores
- Alertas de vencimiento (30 días)

## 📊 Casos de Uso

### Auditoría de Licencias
1. Generar reporte completo
2. Filtrar por estado "Expired" o "Expiring Soon"
3. Exportar lista para renovación

### Asignación de Nuevo Empleado
1. Crear/asignar equipo al empleado
2. Instalar software necesario desde el equipo
3. Las licencias se asignan automáticamente

### Control de Costos
1. Vista de software con costos totales
2. Reporte de utilización por departamento
3. Análisis de costo por licencia

## 🔍 Campos Principales

### Software
- `name`: Nombre del software
- `version`: Versión
- `category_id`: Categoría
- `license_type`: Tipo de licencia
- `total_licenses`: Licencias totales
- `used_licenses`: Licencias en uso
- `expiry_date`: Fecha de vencimiento

### Licencias
- `license_key`: Código (protegido)
- `license_key_masked`: Código enmascarado
- `equipment_id`: Equipo asignado
- `state`: Estado de la licencia
- `max_installations`: Instalaciones máximas

### Asignaciones
- `software_id`: Software instalado
- `equipment_id`: Equipo
- `license_id`: Licencia utilizada
- `start_date`: Fecha de instalación
- `state`: Estado de instalación

## 🐛 Solución de Problemas

### Licencias no se asignan automáticamente
- Verificar que existan licencias disponibles
- Comprobar que `state = 'available'`
- Revisar límites de instalación

### Códigos de licencia visibles para todos
- Verificar grupos de usuario
- Aplicar permisos de "License Manager"
- Revisar configuración de seguridad

### Reportes sin datos
- Verificar asignaciones de empleados a equipos
- Comprobar instalaciones de software activas
- Revisar filtros aplicados

## 📞 Soporte

Para soporte técnico o consultas:
- Issues: GitHub del proyecto
- Documentación: Wiki del módulo
- Comunidad: Foros OCA

## 📜 Licencia

LGPL-3.0 - Ver archivo LICENSE para detalles

## 🤝 Contribuciones

Las contribuciones son bienvenidas. Por favor:
1. Fork del proyecto
2. Crear rama para feature
3. Commit con mensajes descriptivos
4. Pull request con descripción detallada

---

**Desarrollado con ❤️ para la comunidad Odoo**