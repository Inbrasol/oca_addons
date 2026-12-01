# Copyright 2026 INBRASOL
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
import base64
import io
import logging
import re

from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError

_logger = logging.getLogger(__name__)

try:
    from openpyxl import Workbook, load_workbook
except ImportError:  # pragma: no cover
    Workbook = load_workbook = None
    _logger.debug("openpyxl no disponible: la importación/exportación Excel no funcionará.")


EXTID_HEADERS = {
    "id", "id_externo", "id externo", "external_id", "external id",
    "xmlid", "xml_id", "xml id",
}
CODE_HEADERS = {"codigo", "código", "code", "default_code", "referencia", "ref"}
NAME_HEADERS = {"nombre", "name", "producto", "product", "descripcion", "descripción"}

# Prefijos de cabecera que identifican, para cada segmento, la columna de
# precio y la de unidad mínima. El resto de la cabecera es el nombre del
# segmento (p. ej. "PRECIO Público General" -> segmento "Público General").
PRICE_PREFIXES = ("precio ",)
MINQTY_PREFIXES = (
    "und min ",
    "und. min ",
    "unidad minima ",
    "unidad mínima ",
    "umv ",
)
# Prefijos que identifican la columna de unidad de medida de un segmento
# (p. ej. "UDM Mayorista" -> segmento "Mayorista"). El valor de la celda es el
# nombre de la unidad de medida (Docena, Caja, ...). Deben ser distintos de los
# prefijos de unidad mínima para no confundirse ("udm " != "und min ").
UOM_PREFIXES = (
    "udm ",
    "u de m ",
    "unidad de medida ",
    "uom ",
)


def _to_float(value):
    """Convierte a float un valor de celda tolerando formatos de moneda.

    Acepta números nativos de la hoja y textos como "S/  0,78", "1.234,56",
    "1,234.56" o "$ 12.50". Elimina símbolos de moneda y espacios, y detecta
    el separador decimal. Devuelve None si la celda está vacía o no es un
    número (esas celdas no generan regla de precio)."""
    if value in (None, ""):
        return None
    # Valores numéricos nativos de la hoja se usan tal cual.
    if isinstance(value, (int, float)):
        return float(value)
    # Texto: quitar todo lo que no sea dígito, coma, punto o signo negativo
    # (elimina "S/", "$", espacios, etc.).
    text = re.sub(r"[^0-9,.\-]", "", str(value).strip())
    if text in ("", "-", ".", ","):
        return None
    if "," in text and "." in text:
        # Ambos separadores: el último es el decimal, el otro es de miles.
        if text.rfind(",") > text.rfind("."):
            text = text.replace(".", "").replace(",", ".")  # 1.234,56
        else:
            text = text.replace(",", "")  # 1,234.56
    elif "," in text:
        # Solo coma => separador decimal ("0,78" -> "0.78").
        text = text.replace(",", ".")
    # Solo punto (o sin separadores) ya es un decimal válido.
    try:
        return float(text)
    except (ValueError, TypeError):
        return None


def _norm(value):
    """Normaliza una cabecera para comparaciones (minúsculas, espacios
    colapsados)."""
    return " ".join(str(value).strip().lower().split())


class ProductPricelistQtyPlan(models.Model):
    _name = "product.pricelist.qty.plan"
    _description = "Tarifa por cantidad (carga de precios)"
    _order = "name"

    name = fields.Char(string="Nombre", required=True)
    active = fields.Boolean(default=True)
    state = fields.Selection(
        [
            ("borrador", "Borrador"),
            ("tabla", "Tabla generada"),
            ("aplicado", "Aplicado"),
            ("cancelado", "Cancelado"),
        ],
        string="Estado",
        default="borrador",
        required=True,
        copy=False,
        index=True,
        help="Borrador: aún no se ha generado la tabla de precios.\n"
        "Tabla generada: hay celdas cargadas pendientes de volcar a la lista "
        "de precios (o los precios cambiaron desde el último volcado).\n"
        "Aplicado: los precios están volcados en la lista de precios.\n"
        "Cancelado: se retiraron los items de la lista de precios y la tarifa "
        "queda bloqueada.",
    )
    pricelist_id = fields.Many2one(
        "product.pricelist",
        string="Lista de precios",
        required=True,
        ondelete="cascade",
        help="Lista de precios nativa donde se generarán los items "
        "(aplica en cotizaciones y Punto de Venta).",
    )
    company_id = fields.Many2one(
        related="pricelist_id.company_id", store=True, readonly=True
    )
    currency_id = fields.Many2one(
        related="pricelist_id.currency_id", store=True, readonly=True
    )

    # --- Productos a incluir al generar la tabla ---
    categ_ids = fields.Many2many(
        "product.category", string="Categorías",
        help="Se incluirán los productos de estas categorías (y subcategorías).",
    )
    product_tmpl_ids = fields.Many2many(
        "product.template", string="Productos adicionales"
    )

    range_ids = fields.One2many(
        "product.pricelist.qty.plan.range", "plan_id", string="Rangos", copy=True
    )
    cell_ids = fields.One2many(
        "product.pricelist.qty.plan.cell", "plan_id", string="Precios", copy=False
    )
    cell_count = fields.Integer(compute="_compute_counts")
    product_count = fields.Integer(compute="_compute_counts")
    item_count = fields.Integer(
        string="Items generados", compute="_compute_counts"
    )

    @api.depends("cell_ids", "cell_ids.pricelist_item_id")
    def _compute_counts(self):
        for plan in self:
            plan.cell_count = len(plan.cell_ids)
            plan.product_count = len(plan.cell_ids.product_id)
            plan.item_count = len(plan.cell_ids.pricelist_item_id)

    def _check_editable(self):
        """Una tarifa cancelada no se toca hasta volverla a borrador."""
        for plan in self:
            if plan.state == "cancelado":
                raise UserError(
                    _(
                        "La tarifa '%s' está cancelada. Pulsa 'Volver a "
                        "borrador' para poder modificarla.",
                        plan.name,
                    )
                )

    # ------------------------------------------------------------------
    # Selección de productos
    # ------------------------------------------------------------------
    def _get_products(self):
        self.ensure_one()
        Product = self.env["product.product"]
        products = self.product_tmpl_ids.product_variant_ids
        if self.categ_ids:
            products |= Product.search(
                [("categ_id", "child_of", self.categ_ids.ids)]
            )
        return products.filtered("active")

    # ------------------------------------------------------------------
    # Generar tabla (celdas producto x rango)
    # ------------------------------------------------------------------
    def action_generate_cells(self):
        Cell = self.env["product.pricelist.qty.plan.cell"]
        self._check_editable()
        for plan in self:
            if not plan.range_ids:
                raise UserError(
                    _("Define al menos un segmento en la tarifa '%s'.", plan.name)
                )
            products = plan._get_products()
            if not products:
                raise UserError(
                    _(
                        "No hay productos seleccionados en la tarifa '%s' "
                        "(elige categorías o productos).",
                        plan.name,
                    )
                )
            existing = {
                (c.product_id.id, c.range_id.id): c for c in plan.cell_ids
            }
            wanted = set()
            vals_list = []
            for product in products:
                for rng in plan.range_ids:
                    key = (product.id, rng.id)
                    wanted.add(key)
                    if key not in existing:
                        vals_list.append(
                            {
                                "plan_id": plan.id,
                                "product_id": product.id,
                                "range_id": rng.id,
                                "min_qty": rng.default_min_qty,
                                "product_uom_id": rng.default_uom_id.id,
                            }
                        )
            if vals_list:
                Cell.create(vals_list)
            # Eliminar celdas que ya no corresponden (producto fuera de selección)
            obsolete = plan.cell_ids.filtered(
                lambda c: (c.product_id.id, c.range_id.id) not in wanted
            )
            changed = bool(vals_list) or bool(obsolete)
            obsolete.unlink()
            # Si la tabla cambió, la tarifa vuelve a estar pendiente de volcar.
            if plan.state == "borrador" or changed:
                plan.state = "tabla"
        return True

    @api.model
    def _xmlid_for_product(self, product):
        """Devuelve el ID externo (XML ID) del producto; si no tiene, crea uno
        estable y determinista para que la exportación/importación sea fiable."""
        xmlid = product.get_external_id().get(product.id)
        if xmlid:
            return xmlid
        module = "__export__"
        name = "product_product_%s" % product.id
        self.env["ir.model.data"].create(
            {
                "module": module,
                "name": name,
                "model": "product.product",
                "res_id": product.id,
            }
        )
        return "%s.%s" % (module, name)

    # ------------------------------------------------------------------
    # Exportar plantilla Excel (formato ancho)
    # ------------------------------------------------------------------
    def action_export_template(self):
        self.ensure_one()
        if Workbook is None:
            raise UserError(
                _("Falta la librería 'openpyxl'. Instálala con: pip install openpyxl")
            )
        if not self.range_ids:
            raise UserError(_("Define al menos un segmento antes de exportar."))
        segments = self.range_ids.sorted(lambda r: (r.sequence, r.name))
        wb = Workbook()
        ws = wb.active
        ws.title = "Tarifa"
        # "UOM_PRODUCTO" es la unidad de medida base del producto, solo como
        # referencia informativa al llenar la plantilla. El import la ignora
        # (no empieza por ningún prefijo de segmento: "uom " requiere espacio).
        header = ["id", "codigo", "nombre", "UOM_PRODUCTO"]
        for seg in segments:
            header.append("PRECIO %s" % seg.name)
            header.append("UND MIN %s" % seg.name)
            header.append("UDM %s" % seg.name)
        ws.append(header)

        price_map = {
            (c.product_id.id, c.range_id.id): c.price for c in self.cell_ids
        }
        minq_map = {
            (c.product_id.id, c.range_id.id): c.min_qty for c in self.cell_ids
        }
        uom_map = {
            (c.product_id.id, c.range_id.id): c.product_uom_id
            for c in self.cell_ids
        }
        products = self.cell_ids.product_id.sorted(
            lambda p: (p.default_code or "", p.display_name)
        )
        for product in products:
            row = [
                self._xmlid_for_product(product),
                product.default_code or "",
                product.display_name,
                product.uom_id.name or "",
            ]
            for seg in segments:
                row.append(price_map.get((product.id, seg.id), 0.0))
                row.append(
                    minq_map.get((product.id, seg.id), seg.default_min_qty)
                )
                uom = uom_map.get((product.id, seg.id)) or seg.default_uom_id
                row.append(uom.name or "" if uom else "")
            ws.append(row)

        bio = io.BytesIO()
        wb.save(bio)
        attachment = self.env["ir.attachment"].create(
            {
                "name": "tarifa_%s.xlsx" % (self.name or "plan"),
                "type": "binary",
                "datas": base64.b64encode(bio.getvalue()),
                "mimetype": "application/vnd.openxmlformats-officedocument."
                "spreadsheetml.sheet",
            }
        )
        return {
            "type": "ir.actions.act_url",
            "url": "/web/content/%s?download=true" % attachment.id,
            "target": "self",
        }

    def action_open_import_wizard(self):
        self.ensure_one()
        self._check_editable()
        return {
            "type": "ir.actions.act_window",
            "name": _("Importar precios"),
            "res_model": "product.pricelist.qty.plan.import",
            "view_mode": "form",
            "target": "new",
            "context": {"default_plan_id": self.id},
        }

    # ------------------------------------------------------------------
    # Generar tarifa: volcar celdas a items nativos de la lista de precios
    # ------------------------------------------------------------------
    def action_generate_pricelist(self):
        Item = self.env["product.pricelist.item"]
        self._check_editable()
        for plan in self:
            if not plan.cell_ids:
                raise UserError(
                    _(
                        "La tarifa '%s' no tiene precios cargados. Genera "
                        "primero la tabla.",
                        plan.name,
                    )
                )
            for cell in plan.cell_ids:
                # No generar items de tarifa para productos archivados aunque
                # exista la celda (el producto pudo archivarse después).
                if not cell.product_id.active:
                    if cell.pricelist_item_id:
                        cell.pricelist_item_id.unlink()
                    continue
                if cell.price > 0:
                    vals = {
                        "pricelist_id": plan.pricelist_id.id,
                        "applied_on": "0_product_variant",
                        "product_id": cell.product_id.id,
                        # Una regla de variante lleva también la plantilla: es
                        # la convención del core (create() conserva
                        # product_tmpl_id para '0_product_variant' y el onchange
                        # lo rellena). Sin esto el item no cuelga del producto y
                        # no se ve en su ficha.
                        "product_tmpl_id": cell.product_id.product_tmpl_id.id,
                        "categ_id": False,
                        "min_quantity": cell.min_qty,
                        "compute_price": "fixed",
                        "fixed_price": cell.price,
                        "product_uom_id": cell.product_uom_id.id,
                    }
                    if cell.pricelist_item_id:
                        cell.pricelist_item_id.write(vals)
                    else:
                        cell.pricelist_item_id = Item.create(vals)
                elif cell.pricelist_item_id:
                    # precio 0 o vacío => quitar el item generado
                    cell.pricelist_item_id.unlink()
            plan.state = "aplicado"
        return True

    # ------------------------------------------------------------------
    # Estado
    # ------------------------------------------------------------------
    def action_cancel(self):
        """Retira de la lista de precios los items generados y bloquea la
        tarifa. Las celdas y sus precios se conservan."""
        self.cell_ids.pricelist_item_id.unlink()
        self.state = "cancelado"
        return True

    def action_reset_to_draft(self):
        self.state = "borrador"
        return True

    def action_view_items(self):
        self.ensure_one()
        return {
            "name": _("Items de tarifa: %s", self.name),
            "type": "ir.actions.act_window",
            "res_model": "product.pricelist.item",
            "view_mode": "list,form",
            "domain": [("qty_plan_id", "=", self.id)],
        }

    def action_view_cells(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Precios: %s", self.name),
            "res_model": "product.pricelist.qty.plan.cell",
            "view_mode": "pivot,list",
            "domain": [("plan_id", "=", self.id)],
            "context": {
                "search_default_plan_id": self.id,
                "pivot_row_groupby": ["product_id"],
                "pivot_column_groupby": ["min_qty"],
                "pivot_measures": ["price"],
            },
        }

    def action_view_final_table(self):
        self.ensure_one()
        return self.pricelist_id.action_open_qty_matrix()

    def unlink(self):
        self.cell_ids.pricelist_item_id.unlink()
        return super().unlink()


class ProductPricelistQtyPlanRange(models.Model):
    _name = "product.pricelist.qty.plan.range"
    _description = "Segmento de precio de la tarifa"
    _order = "sequence, name"

    plan_id = fields.Many2one(
        "product.pricelist.qty.plan",
        string="Tarifa",
        required=True,
        ondelete="cascade",
    )
    sequence = fields.Integer(default=10)
    name = fields.Char(
        string="Segmento",
        required=True,
        help="Nombre del segmento de precio, p. ej. 'Público General', "
        "'Menudeo Fidelidad', 'Mayorista', 'Distribución'.",
    )
    default_min_qty = fields.Float(
        string="Unidad mínima por defecto",
        digits="Product Unit of Measure",
        default=1,
        help="Valor con el que se prellena la unidad mínima de este segmento "
        "al generar la tabla. Después puede ajustarse por producto.",
    )
    default_uom_id = fields.Many2one(
        "uom.uom",
        string="Unidad de medida por defecto",
        help="Opcional. Si se indica, las celdas de este segmento se prellenan "
        "con esta unidad de medida (Docena, Caja, ...) y el precio se ofrece "
        "como precio por UdM en el POS. Déjalo vacío para precio por unidad "
        "base.",
    )

    _uniq_plan_name = models.Constraint(
        "unique(plan_id, name)",
        "Ya existe un segmento con ese nombre en esta tarifa.",
    )


class ProductPricelistQtyPlanCell(models.Model):
    _name = "product.pricelist.qty.plan.cell"
    _description = "Precio por producto y segmento"
    _order = "product_id, range_id"
    _rec_name = "product_id"

    plan_id = fields.Many2one(
        "product.pricelist.qty.plan",
        string="Tarifa",
        required=True,
        ondelete="cascade",
        index=True,
    )
    product_id = fields.Many2one(
        "product.product",
        string="Producto",
        required=True,
        ondelete="cascade",
        index=True,
    )
    range_id = fields.Many2one(
        "product.pricelist.qty.plan.range",
        string="Segmento",
        required=True,
        ondelete="cascade",
    )
    default_code = fields.Char(related="product_id.default_code", store=True)
    categ_id = fields.Many2one(related="product_id.categ_id", store=True)
    allowed_uom_ids = fields.Many2many(
        "uom.uom", string="UdM permitidas", compute="_compute_allowed_uom_ids"
    )

    @api.depends("product_id")
    def _compute_allowed_uom_ids(self):
        for cell in self:
            cell.allowed_uom_ids = cell.product_id.uom_id | cell.product_id.uom_ids
    product_uom_id = fields.Many2one(
        "uom.uom",
        string="Unidad de medida",
        help="Opcional. Si se indica, este precio corresponde a esa unidad de "
        "medida (Docena, Caja, ...) y el POS lo ofrece como precio por UdM. "
        "Déjalo vacío para un precio por la unidad base del producto.",
    )
    min_qty = fields.Float(
        string="Unidad mínima",
        digits="Product Unit of Measure",
        default=1,
        help="Cantidad a partir de la cual aplica este precio para el producto.",
    )
    price = fields.Monetary(string="Precio", currency_field="currency_id")
    currency_id = fields.Many2one(related="plan_id.currency_id", store=True)
    pricelist_item_id = fields.Many2one(
        "product.pricelist.item", string="Item generado", readonly=True, copy=False
    )

    _uniq_cell = models.Constraint(
        "unique(plan_id, product_id, range_id)",
        "Celda duplicada (producto + segmento) en la tarifa.",
    )

    def write(self, vals):
        res = super().write(vals)
        # Si cambian los datos que alimentan el item de tarifa, la tarifa deja
        # de estar al día: vuelve a 'Tabla generada' hasta que se regenere.
        if {"price", "min_qty", "product_uom_id"} & set(vals):
            self.plan_id.filtered(
                lambda p: p.state == "aplicado"
            ).state = "tabla"
        return res

    def unlink(self):
        self.pricelist_item_id.unlink()
        return super().unlink()


class ProductPricelistQtyPlanImport(models.TransientModel):
    _name = "product.pricelist.qty.plan.import"
    _description = "Importar precios por cantidad desde Excel"

    plan_id = fields.Many2one(
        "product.pricelist.qty.plan", string="Tarifa", required=True
    )
    file = fields.Binary(string="Archivo Excel (.xlsx)", required=True)
    filename = fields.Char()
    create_missing_ranges = fields.Boolean(
        string="Crear segmentos faltantes",
        default=True,
        help="Si una columna del Excel no coincide con un segmento existente, "
        "lo crea.",
    )
    create_missing_cells = fields.Boolean(
        string="Crear filas faltantes",
        default=True,
        help="Crea la celda producto/segmento si aún no existe en la tarifa.",
    )

    def _find_uom(self, name, cache):
        """Resuelve una unidad de medida por su nombre (tolerante a mayúsculas
        y acentos vía búsqueda ilike). Cachea el resultado por nombre
        normalizado. Devuelve el registro uom.uom o False."""
        key = _norm(name)
        if key in cache:
            return cache[key]
        uom = self.env["uom.uom"].search([("name", "=ilike", name)], limit=1)
        cache[key] = uom or False
        return cache[key]

    def action_import(self):
        self.ensure_one()
        if load_workbook is None:
            raise UserError(
                _("Falta la librería 'openpyxl'. Instálala con: pip install openpyxl")
            )
        plan = self.plan_id
        plan._check_editable()
        Range = self.env["product.pricelist.qty.plan.range"]
        Cell = self.env["product.pricelist.qty.plan.cell"]
        Product = self.env["product.product"]

        try:
            data = base64.b64decode(self.file)
            wb = load_workbook(io.BytesIO(data), read_only=True, data_only=True)
        except Exception as exc:
            raise UserError(_("No se pudo leer el archivo: %s", exc))
        ws = wb.active
        rows = ws.iter_rows(values_only=True)
        try:
            header = next(rows)
        except StopIteration:
            raise UserError(_("El archivo está vacío."))

        # Mapear columnas: cada segmento tiene una columna de precio
        # ("PRECIO <segmento>") y otra de unidad mínima ("UND MIN <segmento>").
        extid_col = None
        code_col = None
        price_cols = {}  # índice de columna -> segmento (record)
        minq_cols = {}  # índice de columna -> segmento (record)
        uom_cols = {}  # índice de columna -> segmento (record)
        uom_cache = {}  # nombre normalizado de UdM -> uom.uom (o False)
        segs_by_norm = {_norm(s.name): s for s in plan.range_ids}
        for idx, raw in enumerate(header):
            if raw is None:
                continue
            label = _norm(raw)
            if label in EXTID_HEADERS:
                extid_col = idx
                continue
            if label in CODE_HEADERS:
                code_col = idx
                continue
            if label in NAME_HEADERS:
                continue
            kind = seg_name = None
            for prefix in PRICE_PREFIXES:
                if label.startswith(prefix):
                    kind, seg_name = "price", label[len(prefix):].strip()
                    break
            if kind is None:
                for prefix in UOM_PREFIXES:
                    if label.startswith(prefix):
                        kind, seg_name = "uom", label[len(prefix):].strip()
                        break
            if kind is None:
                for prefix in MINQTY_PREFIXES:
                    if label.startswith(prefix):
                        kind, seg_name = "min", label[len(prefix):].strip()
                        break
            if kind is None or not seg_name:
                continue
            seg = segs_by_norm.get(_norm(seg_name))
            if not seg and self.create_missing_ranges:
                seg = Range.create({"plan_id": plan.id, "name": seg_name})
                segs_by_norm[_norm(seg_name)] = seg
            if seg:
                if kind == "price":
                    price_cols[idx] = seg
                elif kind == "uom":
                    uom_cols[idx] = seg
                else:
                    minq_cols[idx] = seg

        if extid_col is None and code_col is None:
            raise UserError(
                _("No se encontró la columna 'id' (ID externo) ni 'codigo' en la cabecera.")
            )
        if not price_cols:
            raise UserError(
                _(
                    "No se encontró ninguna columna de precio en la cabecera "
                    "(deben empezar por 'PRECIO ', p. ej. 'PRECIO Mayorista')."
                )
            )

        cells_by_key = {
            (c.product_id.id, c.range_id.id): c for c in plan.cell_ids
        }
        updated, created, errors = 0, 0, []
        uom_errors = set()
        new_cells = []
        for row in rows:
            if not row:
                continue
            product = None
            identifier = ""
            # 1) Mapear por ID externo (XML ID) — clave estable y preferida
            if extid_col is not None and extid_col < len(row):
                xmlid = row[extid_col]
                if xmlid not in (None, ""):
                    identifier = str(xmlid).strip()
                    rec = self.env.ref(identifier, raise_if_not_found=False)
                    if rec and rec._name == "product.product":
                        product = rec
                    elif rec and rec._name == "product.template":
                        # El ID externo puede apuntar a la plantilla (caso más
                        # común en exportaciones estándar de Odoo): usar su
                        # variante. Si tiene una sola variante, es inequívoco.
                        variants = rec.product_variant_ids
                        if len(variants) == 1:
                            product = variants
                        elif variants:
                            errors.append(
                                _("%s (plantilla con varias variantes)", identifier)
                            )
                            continue
            # 2) Respaldo: mapear por código (default_code)
            if not product and code_col is not None and code_col < len(row):
                code = row[code_col]
                if code not in (None, ""):
                    identifier = identifier or str(code).strip()
                    product = Product.search(
                        [("default_code", "=", str(code).strip())], limit=1
                    )
            # No importar precios de productos archivados (el env.ref por XML ID
            # puede resolver un producto inactivo, saltándose el active_test).
            if product and not product.active:
                product = None
            if not product:
                if identifier:
                    errors.append(identifier)
                continue
            # Unidad mínima leída en esta fila, por segmento.
            row_minq = {}
            for col_idx, seg in minq_cols.items():
                if col_idx >= len(row):
                    continue
                mq = _to_float(row[col_idx])
                if mq is not None:
                    row_minq[seg.id] = mq
            # Unidad de medida leída en esta fila, por segmento.
            row_uom = {}
            for col_idx, seg in uom_cols.items():
                if col_idx >= len(row):
                    continue
                raw_uom = row[col_idx]
                if raw_uom in (None, ""):
                    continue
                uom = self._find_uom(str(raw_uom).strip(), uom_cache)
                if uom:
                    row_uom[seg.id] = uom.id
                else:
                    uom_errors.add(str(raw_uom).strip())
            for col_idx, seg in price_cols.items():
                if col_idx >= len(row):
                    continue
                price = _to_float(row[col_idx])
                if price is None:
                    continue
                mq = row_minq.get(seg.id)
                uom_id = row_uom.get(seg.id)
                cell = cells_by_key.get((product.id, seg.id))
                if cell:
                    cell.price = price
                    if mq is not None:
                        cell.min_qty = mq
                    if uom_id is not None:
                        cell.product_uom_id = uom_id
                    updated += 1
                elif self.create_missing_cells:
                    vals = {
                        "plan_id": plan.id,
                        "product_id": product.id,
                        "range_id": seg.id,
                        "price": price,
                    }
                    if mq is not None:
                        vals["min_qty"] = mq
                    if uom_id is not None:
                        vals["product_uom_id"] = uom_id
                    new_cells.append(vals)
                    created += 1
        if new_cells:
            Cell.create(new_cells)
        # Hay precios cargados pendientes de volcar a la lista de precios.
        if (updated or created) and plan.state in ("borrador", "aplicado"):
            plan.state = "tabla"

        message = _("Precios actualizados: %s · creados: %s", updated, created)
        if errors:
            message += _(
                "\nProductos no encontrados (por código): %s",
                ", ".join(errors[:20]) + ("…" if len(errors) > 20 else ""),
            )
        if uom_errors:
            uom_list = sorted(uom_errors)
            message += _(
                "\nUnidades de medida no encontradas: %s",
                ", ".join(uom_list[:20]) + ("…" if len(uom_list) > 20 else ""),
            )
        return {
            "type": "ir.actions.client",
            "tag": "display_notification",
            "params": {
                "title": _("Importación finalizada"),
                "message": message,
                "type": "warning" if (errors or uom_errors) else "success",
                "sticky": bool(errors or uom_errors),
                "next": {"type": "ir.actions.act_window_close"},
            },
        }
