/** @odoo-module */

import { patch } from "@web/core/utils/patch";
import { usePos } from "@point_of_sale/app/hooks/pos_hook";
import { Orderline } from "@point_of_sale/app/components/orderline/orderline";

// Expone la config del POS en la línea de la orden para poder mostrar
// condicionalmente el código interno (default_code) del producto.
patch(Orderline.prototype, {
    setup() {
        super.setup(...arguments);
        this.pos = usePos();
    },
});
