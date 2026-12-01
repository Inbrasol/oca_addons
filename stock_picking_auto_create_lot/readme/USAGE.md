To use this module you need to:

1.  Go to a *Product \> General Information tab*.
2.  Set a tracking option for this product.
3.  Set auto create lot.
4.  Go to *Inventory \> Incoming* and create one.
5.  Validate picking without lot.

One-off lot creation (INBRASOL, e.g. the opening stock load, kits included):

1.  Select the transfers in the list (or open one) and run *Crear lotes
    automáticos* (button *Crear lotes* on the form).
2.  Every lot-tracked line without a lot gets a new lot, kit components
    included. No flag on the product or the operation type is needed, and
    nothing is left configured for later operations.
3.  Expiration date (with `product_expiry`): the product's expiration days from
    the transfer date, or the date typed in the wizard for products without
    days. Serial-tracked lines are left untouched.
4.  Tick *Validar los traslados* to validate them right away.
