This new workflow can be activated by company and by supplier.

To activate the new workflow by company:

1.  Go to 'Purchase \> Configuration \> Settings'.
2.  In the *Orders* section you can set the *State 'Approved' in
    Purchase Orders*.

To activate the new workflow by supplier:

1.  Open the supplier form view.
2.  In the *Purchase* section in the *Sales & Purchases* tab the field
    *Purchase requires second approval* allows you to select the policy
    to apply for the current supplier. 'Never' \| 'Always' \| 'Based on
    company policy'

## Notificaciones de aprobación

En 'Compras \> Configuración \> Ajustes', sección *Orders*:

1.  *Aprobadores de compras*: usuarios autorizados a aprobar o rechazar.
    Si se deja vacío se notifica a los administradores de compras de la
    compañía.
2.  *Canal de notificación de compras*: cómo se entrega el mensaje del
    chatter. 'No notificar' \| 'Notificación de Odoo' (bandeja) \|
    'Correo electrónico' (por defecto).
3.  *Notificación push de compras*: envía además una notificación push al
    móvil o navegador. Es independiente del canal anterior, de modo que el
    aprobador puede recibir correo **y** push a la vez.

La notificación push requiere que las claves VAPID estén generadas en
'Ajustes \> Ajustes generales \> Discusiones \> Notificaciones push' y que
cada aprobador haya aceptado las notificaciones en la app móvil de Odoo o
en su navegador. Al tocar la notificación se abre directamente la orden de
compra.

Los cuatro correos del flujo (solicitud, aprobación, rechazo y liberación)
son plantillas editables en 'Ajustes \> Técnico \> Correo electrónico \>
Plantillas de correo', con el prefijo *Compras:*.
