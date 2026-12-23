================================
Precios escalonados por cantidad
================================

Define precios escalonados por cantidad (precio fijo, factor o descuento %)
por **producto** o por **categoría**, en una sola pantalla fácil de cargar.
Al pulsar **Generar tarifa**, el módulo crea/actualiza los *items* de la
**lista de precios nativa** de Odoo, por lo que los precios aplican
automáticamente tanto en **cotizaciones/ventas** como en **Punto de Venta**.

Funcionalidad
=============

* Reglas por **producto** o por **categoría de producto**.
* Escalones con **cantidad mínima** + uno de:

  * **Precio fijo** (ej. min 1 → S/0.19, min 3 → S/0.16, min 12 → S/0.11).
  * **Factor** sobre un precio base (ej. min 10 → factor 0.90 = -10%).
  * **Descuento %** sobre un precio base.

* Base configurable para Factor/Descuento: Precio de venta, Costo u Otra lista.
* Genera **product.pricelist.item** nativos (con ``min_quantity``), que Odoo
  evalúa por cantidad en Ventas y POS sin código adicional.
* Botón inteligente para ver los items generados; al borrar la regla o un
  escalón se eliminan sus items.

Uso
===

1. Ventas → Configuración → Productos → **Precios por cantidad**.
2. Crea una regla: elige la **lista de precios**, el destino (producto o
   categoría) y los **escalones**.
3. Pulsa **Generar tarifa**.
4. Asigna la lista de precios al cliente / sesión de POS como siempre.

Notas
=====

* Sin unidad de medida (o con la unidad base), el precio y la ``cantidad
  mínima`` se expresan en la unidad base del producto, como en Odoo estándar.
* Con otra unidad (Docena, Caja...), la regla solo aplica cuando se vende en esa
  unidad, y el precio fijo y la cantidad mínima se expresan en ella. A igual
  destino gana a las reglas de la unidad base. Ejemplo: Unidad a S/ 10 y Caja de
  6 a S/ 50; una línea de 1 Caja sale a S/ 50 y una de 6 Unidades a S/ 60.
* La unidad de cada precio se ve en la pestaña **Precios** de la ficha del
  producto y en la propia lista de precios.
* El modo **Precio fijo** ignora la base de cálculo.
* Ejemplo "pernos": regla por categoría, base = Precio de venta, escalón
  min 1 factor 1.0, min 10 factor 0.9, min 50 factor 0.8.

Licencia
========

AGPL-3.
