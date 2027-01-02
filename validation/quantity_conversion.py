def convert_to_quintal(quantity, unit):
    """
    Convert Bags, Kg and Qtl into Quintals.

    Business rule:
    1 Bag = 70 Kg
    1 Qtl = 100 Kg
    """

    quantity = float(quantity)
    unit = str(unit).strip().lower()

    if unit == "qtl":
        return quantity

    elif unit == "kg":
        return quantity / 100

    elif unit == "bags":
        return (quantity * 70) / 100

    else:
        raise ValueError(f"Unsupported unit: {unit}")