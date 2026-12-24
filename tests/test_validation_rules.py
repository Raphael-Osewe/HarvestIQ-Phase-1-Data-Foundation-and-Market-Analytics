from run_monthly_pipeline import find_conflicting_transaction_ids
import pandas as pd
import pytest

from run_monthly_pipeline import validate_column
from validation.validation_rules import VALIDATION_RULES


def make_data(column, values):
    return pd.DataFrame({column: values})


@pytest.mark.parametrize(
    "column,values,expected_failures",
    [
        ("TXN_NO", ["TX001", "", None], 2),
        ("TYPE", ["Purchase", "", None], 2),
        ("PARTY_NAME", ["Farmer A", "", None], 2),
        ("VARIETY", ["Finger", "", None], 2),
        ("GRADE", ["Grade A", "", None], 2),
        ("UNIT", ["KG", "", None], 2),
    ],
)
def test_required_text_fields(column, values, expected_failures):
    result = validate_column(make_data(column, values), column)
    assert result["failed_rows"] == expected_failures


def test_mobile_validation():
    df = make_data("MOBILE", ["9876543210", "12345", "", None])
    result = validate_column(df, "MOBILE")
    assert result["failed_rows"] == 1


def test_date_validation():
    df = make_data("TXN_DATE", ["24/12/2026", "invalid", None])
    result = validate_column(df, "TXN_DATE")
    assert result["failed_rows"] == 2


@pytest.mark.parametrize("column", ["QTY", "RATE", "AMOUNT"])
def test_positive_numeric_fields(column):
    df = make_data(column, [10, 0, -5, "invalid"])
    result = validate_column(df, column)
    assert result["failed_rows"] == 3


def test_optional_fields_allow_missing_values():
    optional_columns = [
        "PARTY_CODE", "MOBILE", "VILLAGE", "MARKET",
        "PAY_DATE", "REMARKS", "CROP_YEAR",
    ]

    for column in optional_columns:
        df = make_data(column, [None, ""])
        result = validate_column(df, column)
        assert result["failed_rows"] == 0, column

def test_crop_year_formats():
    df = make_data(
        "CROP_YEAR",
        ["New", "Old", "2026", "25-26", "2025-26", "invalid"],
    )
    result = validate_column(df, "CROP_YEAR")
    assert result["failed_rows"] == 1


def test_curcumin_numeric_and_percentage():
    df = make_data(
        "CURCUMIN",
        ["5.5", "6%", "high", None],
    )
    df["REMARKS"] = ["", "", "", "Curcumin 4.5%"]

    result = validate_column(df, "CURCUMIN")

    assert result["failed_rows"] == 1


def test_all_18_validation_rules_are_defined():
    assert len(VALIDATION_RULES) == 18

def test_conflicting_transaction_id_flags_entire_group():
    df = pd.DataFrame({
        "TXN_NO": ["TX001", "TX001", "TX001", "TX002"],
        "TXN_DATE": ["2026-01-01", "2026-01-01", "2026-01-02", "2026-01-01"],
        "QTY": [10, 10, 15, 20],
    })

    columns = ["TXN_NO", "TXN_DATE", "QTY"]

    result = find_conflicting_transaction_ids(df, columns)

    assert result.tolist() == [True, True, True, False]

def test_blank_curcumin_without_numeric_remarks_fails():
    df = make_data("CURCUMIN", [None, ""])
    df["REMARKS"] = ["No measurement", ""]

    result = validate_column(df, "CURCUMIN")

    assert result["failed_rows"] == 2

def test_curcumin_remarks_fallback():
    df = make_data("CURCUMIN", [None, None, None])
    df["REMARKS"] = [
        "curcumin 3.1",
        "curcumin 4.2",
        "old stock 2024",
    ]

    result = validate_column(df, "CURCUMIN")

    assert result["failed_rows"] == 1


def test_unrelated_remarks_number_is_not_curcumin():
    df = make_data("CURCUMIN", [None])
    df["REMARKS"] = ["old stock 2024"]

    result = validate_column(df, "CURCUMIN")

    assert result["failed_rows"] == 1
