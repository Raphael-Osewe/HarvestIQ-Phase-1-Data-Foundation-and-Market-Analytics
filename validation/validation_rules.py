
# HarvestIQ - Column Validation Rules

VALIDATION_RULES = {

    # Transaction identification
    "TXN_NO": {
        "rule": "Must not be empty",
        "type": "text"
    },

    "TXN_DATE": {
        "rule": "Must contain a valid date",
        "type": "date"
    },

    "TYPE": {
        "rule": "Must not be empty",
        "type": "text"
    },

    # Party information
    "PARTY_CODE": {
        "rule": "If provided, must not be blank",
        "type": "text"
    },

    "PARTY_NAME": {
        "rule": "Must not be empty",
        "type": "text"
    },

    "MOBILE": {
        "rule": "If provided, must contain exactly 10 digits",
        "type": "mobile"
    },

    "VILLAGE": {
        "rule": "If provided, must not be blank",
        "type": "text"
    },

    # Product information
    "VARIETY": {
        "rule": "Must not be empty",
        "type": "text"
    },

    "GRADE": {
        "rule": "Must not be empty",
        "type": "text"
    },

    # Quantity and pricing
    "QTY": {
        "rule": "Must be a positive number",
        "type": "numeric"
    },

    "UNIT": {
        "rule": "Must not be empty",
        "type": "text"
    },

    "RATE": {
        "rule": "Must be a positive number",
        "type": "numeric"
    },

    "AMOUNT": {
        "rule": "Must be a positive number",
        "type": "numeric"
    },

    # Market and payment information
    "MARKET": {
        "rule": "If provided, must not be blank",
        "type": "text"
    },

    "PAY_DATE": {
        "rule": "If provided, must contain a valid date",
        "type": "date"
    },

    "REMARKS": {
        "rule": "If provided, must not be blank",
        "type": "text"
    },

    # Agricultural information
    "CROP_YEAR": {
        "rule": (
            "If provided, must match an observed format: "
            "New, Old, YYYY, YY-YY, or YYYY-YY"
        ),
        "type": "crop_year"
    },

    "CURCUMIN": {
    "rule": (
        "Must contain a numeric percentage. "
        "If blank, check REMARKS for a numeric percentage."
    ),
    "type": "curcumin"
}
}
