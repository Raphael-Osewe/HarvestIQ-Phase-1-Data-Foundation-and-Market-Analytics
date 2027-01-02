from validation.validation_rules import VALIDATION_RULES
from validation.quantity_conversion import convert_to_quintal
import re
from pathlib import Path

import pandas as pd

from validation.validation_rules import VALIDATION_RULES


# --------------------------------------------------
# PROJECT CONFIGURATION
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data" / "raw"
REPORT_DIR = BASE_DIR / "reports" / "monthly"
CLEAN_DIR = BASE_DIR / "data" / "clean"
CLEAN_DIR.mkdir(parents=True, exist_ok=True)

REPORT_DIR.mkdir(parents=True, exist_ok=True)

OPTIONAL_COLUMNS = {
    "PARTY_CODE",
    "MOBILE",
    "VILLAGE",
    "MARKET",
    "PAY_DATE",
    "REMARKS",
    "CROP_YEAR",
    "CURCUMIN",
}

TEST_WORDS = ["test", "demo", "dummy", "sample", "trial"]
PERSONAL_COLUMNS = {"PARTY_NAME", "MOBILE"}


# --------------------------------------------------
# COLUMN VALIDATION
# --------------------------------------------------


def validate_column(df, column):

    values = df[column]
    rule_type = VALIDATION_RULES[column]["type"]

    missing = (
        values.isna()
        | values.astype("string").str.strip().eq("").fillna(False)
    )

    invalid = missing & (column not in OPTIONAL_COLUMNS)
    present = ~missing

    if rule_type == "text":
        pass

    elif rule_type == "date":

        parsed = pd.to_datetime(
            values,
            errors="coerce",
            format="mixed",
            dayfirst=True,
        )

        invalid = invalid | (present & parsed.isna())

    elif rule_type == "mobile":

        valid_mobile = (
            values.astype("string")
            .str.strip()
            .str.fullmatch(r"\d{10}", na=False)
        )

        invalid = invalid | (present & ~valid_mobile)

    elif rule_type == "crop_year":

        accepted = (
            values.astype("string")
            .str.strip()
            .str.fullmatch(
                r"(?i)(New|Old|\d{4}|\d{2}-\d{2}|\d{4}-\d{2})",
                na=False,
            )
        )

        invalid = invalid | (present & ~accepted)

    elif rule_type == "curcumin":

        # Accept numeric values and numeric percentage strings.
        cleaned_values = (
            values.astype("string")
            .str.strip()
            .str.replace("%", "", regex=False)
        )

        numeric_values = pd.to_numeric(
            cleaned_values,
            errors="coerce",
        )

        valid_curcumin = (
            present & numeric_values.notna()
        )

        # If CURCUMIN is blank, inspect REMARKS for a number.
        remarks = (
    df["REMARKS"].astype("string").str.strip()
    if "REMARKS" in df.columns
    else pd.Series("", index=df.index, dtype="string")
)


        # Accept a number from REMARKS only when explicitly
        # associated with the word "curcumin".
        remarks_has_number = remarks.str.contains(
            r"(?i)\bcurcumin\s*[:=-]?\s*\d+(?:\.\d+)?\s*%?\b",
            regex=True,
            na=False,
        )


        fallback_valid = missing & remarks_has_number

        # Qualitative values remain invalid.
        invalid = (
            (present & ~valid_curcumin)
            | (missing & ~fallback_valid)
        )

    elif rule_type == "numeric":

        numeric_values = pd.to_numeric(
            values,
            errors="coerce",
        )

        invalid = invalid | (
            present & numeric_values.isna()
        )

        if column in {"QTY", "RATE", "AMOUNT"}:

            invalid = invalid | (
                present & numeric_values.le(0)
            )

    invalid = invalid.fillna(False).astype(bool)

    failed_count = int(invalid.sum())
    total_count = len(values)

    return {
        "column": column,
        "rule": VALIDATION_RULES[column]["rule"],
        "total_rows": total_count,
        "passed_rows": total_count - failed_count,
        "failed_rows": failed_count,
        "status": "PASS" if failed_count == 0 else "FAIL",
        "failed_mask": invalid,
    }


# --------------------------------------------------
# CONFLICTING TRANSACTION ID DETECTION
# --------------------------------------------------

def find_conflicting_transaction_ids(df, comparison_columns):

    transaction_ids = df["TXN_NO"].astype("string").str.strip()

    valid_id_mask = (
        transaction_ids.notna()
        & transaction_ids.ne("")
    )

    repeated_id = (
        valid_id_mask
        & transaction_ids.duplicated(keep=False)
    )

    conflicting_rows = pd.Series(
        False,
        index=df.index,
    )

    for _, group in df.loc[repeated_id].groupby(
        "TXN_NO",
        dropna=False,
    ):

        if len(group.drop_duplicates(
            subset=comparison_columns
        )) > 1:

            conflicting_rows.loc[group.index] = True

    return conflicting_rows


# --------------------------------------------------
# PROCESS ONE MONTHLY FILE
# --------------------------------------------------

def process_month(data_file):

    month_name = data_file.stem.replace("BTT_book_", "")
    month_report_dir = REPORT_DIR / month_name

    month_report_dir.mkdir(parents=True, exist_ok=True)

    print("\n" + "=" * 60)
    print(f"PROCESSING: {data_file.name}")
    print("=" * 60)

    df = pd.read_csv(
        data_file,
        dtype={"MOBILE": "string"},
    )

    total_rows = len(df)

    # Check required columns
    missing_columns = set(VALIDATION_RULES) - set(df.columns)

    if missing_columns:

        print("ERROR: Missing columns:", sorted(missing_columns))

        return {
            "file": data_file.name,
            "rows": total_rows,
            "columns_checked": 0,
            "passed_columns": 0,
            "failed_columns": len(missing_columns),
            "failed_rows": 0,
            "unique_validation_failed_rows": 0,
            "loaded": 0,
            "set_aside": 0,
            "review_required": 0,
            "accounted_rows": 0,
            "duplicates": 0,
            "test_candidates": 0,
            "curcumin_review": 0,
            "status": "SCHEMA_ERROR",
        }

    # --------------------------------------------------
    # 1. COLUMN AND ROW-LEVEL VALIDATION
    # --------------------------------------------------

    validation_results = []
    row_validation_failures = pd.DataFrame(index=df.index)

    print("\nCOLUMN VALIDATION")

    for column in VALIDATION_RULES:

        result = validate_column(df, column)

        row_validation_failures[column] = result["failed_mask"]

        report_result = {
            key: value
            for key, value in result.items()
            if key != "failed_mask"
        }

        validation_results.append(report_result)

        print(
            f"{column}: {result['status']} | "
            f"Failed rows: {result['failed_rows']}"
        )

    validation_report = pd.DataFrame(validation_results)

    validation_report.to_csv(
        month_report_dir / "validation_report.csv",
        index=False,
    )

    passed_columns = sum(
        result["status"] == "PASS"
        for result in validation_results
    )

    failed_columns = len(validation_results) - passed_columns

    failed_rows = sum(
        result["failed_rows"]
        for result in validation_results
    )

    row_failed_validation = row_validation_failures.any(axis=1)

    unique_validation_failed_rows = int(
        row_failed_validation.sum()
    )

    failed_columns_by_row = row_validation_failures.apply(
        lambda row: ", ".join(row.index[row].tolist()),
        axis=1,
    )

    # --------------------------------------------------
    # 2. DUPLICATE DETECTION AND ROW ACCOUNTING
    # --------------------------------------------------

    df["SOURCE_ROW"] = range(2, len(df) + 2)

    comparison_columns = [
        col for col in df.columns
        if col != "SOURCE_ROW"
    ]

    # Exact duplicate groups
    exact_duplicate_group = df.duplicated(
        subset=comparison_columns,
        keep=False,
    )

    # Extra copies after the first occurrence
    exact_duplicate_copy = df.duplicated(
        subset=comparison_columns,
        keep="first",
    )

    # Detect every row belonging to a conflicting transaction ID
    different_repeated_id = find_conflicting_transaction_ids(
        df,
        comparison_columns,
    )

    accounting = df[
        ["SOURCE_ROW", "TXN_NO"]
    ].copy()

    accounting["STATUS"] = "LOADED"
    accounting["REASON"] = (
        "Passed validation; no duplicate detected"
    )

    # Validation failures
    accounting.loc[
        row_failed_validation, "STATUS"
    ] = "REVIEW_REQUIRED"

    accounting.loc[
        row_failed_validation, "REASON"
    ] = failed_columns_by_row.loc[
        row_failed_validation
    ].apply(
        lambda cols: f"Failed validation: {cols}"
    )

    # Extra exact duplicate copies
    accounting.loc[
        exact_duplicate_copy, "STATUS"
    ] = "SET_ASIDE"

    accounting.loc[
        exact_duplicate_copy, "REASON"
    ] = "Exact duplicate copy"

    duplicate_copy_with_errors = (
        exact_duplicate_copy & row_failed_validation
    )

    accounting.loc[
        duplicate_copy_with_errors, "REASON"
    ] = (
        "Exact duplicate copy; validation failed: "
        + failed_columns_by_row.loc[
            duplicate_copy_with_errors
        ]
    )

    # Repeated transaction IDs with differing contents
    accounting.loc[
        different_repeated_id, "STATUS"
    ] = "REVIEW_REQUIRED"

    accounting.loc[
        different_repeated_id, "REASON"
    ] = "Repeated transaction ID; contents differ"

    repeated_id_with_errors = (
        different_repeated_id & row_failed_validation
    )

    accounting.loc[
        repeated_id_with_errors, "REASON"
    ] = (
        "Repeated transaction ID; contents differ; "
        "validation failed: "
        + failed_columns_by_row.loc[
            repeated_id_with_errors
        ]
    )

    # --------------------------------------------------
    # DUPLICATE INVESTIGATION REPORT
    # --------------------------------------------------

    duplicate_mask = (
        exact_duplicate_group | different_repeated_id
    )

    duplicate_report = df.loc[
        duplicate_mask,
        ["SOURCE_ROW", "TXN_NO"],
    ].copy()

    duplicate_report["REASON"] = (
        "Exact duplicate group; review copies"
    )

    duplicate_report.loc[
        different_repeated_id[different_repeated_id].index,
        "REASON",
    ] = "Repeated transaction ID; contents differ"

    duplicate_report.to_csv(
        month_report_dir / "duplicate_rows.csv",
        index=False,
    )

    # --------------------------------------------------
    # 3. TEST-ROW CANDIDATE SCAN
    # --------------------------------------------------

    check_columns = [
        col for col in df.columns
        if col not in PERSONAL_COLUMNS | {"SOURCE_ROW"}
    ]

    test_candidates = []

    for index, row in df.iterrows():

        reasons = []

        for column in check_columns:

            value = row[column]

            if pd.isna(value):
                continue

            text_value = str(value).strip().lower()

            for word in TEST_WORDS:

                if re.search(
                    rf"(?<![a-z0-9]){re.escape(word)}(?![a-z0-9])",
                    text_value,
                ):

                    reasons.append(
                        f"{column} contains '{word}'"
                    )

        if reasons:

            candidate = row.drop(
                labels=list(PERSONAL_COLUMNS),
                errors="ignore",
            ).to_dict()

            candidate["SOURCE_ROW"] = index + 2
            candidate["REASON"] = "; ".join(reasons)

            test_candidates.append(candidate)

    test_report = pd.DataFrame(test_candidates)

    if test_report.empty:

        test_report = pd.DataFrame(
            columns=["SOURCE_ROW", "TXN_NO", "REASON"]
        )

    test_report.to_csv(
        month_report_dir / "test_rows.csv",
        index=False,
    )

    # Set aside potential test rows.
    # Preserve the earlier accounting reason.
    if not test_report.empty:

        test_candidate_rows = set(
            test_report["SOURCE_ROW"].astype(int)
        )

        test_mask = accounting["SOURCE_ROW"].isin(
            test_candidate_rows
        )

        accounting.loc[
            test_mask, "STATUS"
        ] = "SET_ASIDE"

        accounting.loc[
            test_mask, "REASON"
        ] = (
            accounting.loc[test_mask, "REASON"]
            + "; Potential test row; manual review required"
        )

    # Save final row accounting after all checks
    accounting.to_csv(
        month_report_dir / "row_accounting.csv",
        index=False,
    )

    # --------------------------------------------------
    # 4. CURCUMIN REVIEW
    # --------------------------------------------------


    # --------------------------------------------------
    # 4. CURCUMIN REVIEW
    # --------------------------------------------------

    curcumin_review = pd.DataFrame(
        columns=["SOURCE_ROW", "TXN_NO", "CURCUMIN", "REMARKS", "REASON"]
    )

    curcumin_invalid_mask = row_validation_failures["CURCUMIN"]

    if curcumin_invalid_mask.any():

        curcumin_review = df.loc[
            curcumin_invalid_mask,
            ["SOURCE_ROW", "TXN_NO", "CURCUMIN", "REMARKS"],
        ].copy()

        curcumin_review["REASON"] = (
            "Invalid CURCUMIN percentage or no numeric value found in REMARKS"
        )

    curcumin_review.to_csv(
        month_report_dir / "curcumin_review.csv",
        index=False,
    )


    # --------------------------------------------------
    # 5. MONTHLY SUMMARY
    # --------------------------------------------------

    loaded = int(
        (accounting["STATUS"] == "LOADED").sum()
    )

    set_aside = int(
        (accounting["STATUS"] == "SET_ASIDE").sum()
    )

    review_required = int(
        (accounting["STATUS"] == "REVIEW_REQUIRED").sum()
    )

    accounted_rows = loaded + set_aside + review_required

    # --------------------------------------------------
    # 6. CREATE STANDARDISED CLEAN DATA
    # --------------------------------------------------

    # Only export rows that passed validation and were loaded.
    clean_df = df.loc[
        accounting["STATUS"].eq("LOADED")
    ].copy()

    # Convert every quantity into Quintals.
    clean_df["QTY"] = [
        convert_to_quintal(qty, unit)
        for qty, unit in zip(clean_df["QTY"], clean_df["UNIT"])
    ]

    # Use one standard unit name.
    clean_df["UNIT"] = "Qtl"

    # Do not expose raw personal identifiers in this interim output.
    clean_df = clean_df.drop(
        columns=[
            "PARTY_CODE",
            "PARTY_NAME",
            "MOBILE",
            "VILLAGE",
        ],
        errors="ignore",
    )

    clean_file = CLEAN_DIR / f"{month_name}_clean.csv"

    clean_df.to_csv(clean_file, index=False)

    print("Clean data saved:", clean_file.name)

    print("\nMONTHLY SUMMARY")
    print("----------------")
    print("Source rows:", total_rows)
    print("Columns checked:", len(validation_results))
    print("Columns passed:", passed_columns)
    print("Columns failed:", failed_columns)
    print("Failed column checks:", failed_rows)

    print(
        "Unique rows failing validation:",
        unique_validation_failed_rows,
    )

    print("Loaded:", loaded)
    print("Set aside:", set_aside)
    print("Review required:", review_required)
    print("Total accounted rows:", accounted_rows)
    print("Duplicate rows listed:", len(duplicate_report))
    print("Test candidates:", len(test_report))
    print("CURCUMIN review values:", len(curcumin_review))

    if accounted_rows != total_rows:
        print("WARNING: Row accounting does not reconcile!")

    return {
        "file": data_file.name,
        "rows": total_rows,
        "columns_checked": len(validation_results),
        "passed_columns": passed_columns,
        "failed_columns": failed_columns,
        "failed_rows": failed_rows,
        "unique_validation_failed_rows": unique_validation_failed_rows,
        "loaded": loaded,
        "set_aside": set_aside,
        "review_required": review_required,
        "accounted_rows": accounted_rows,
        "duplicates": len(duplicate_report),
        "test_candidates": len(test_report),
        "curcumin_review": len(curcumin_review),
        "status": (
            "PASS" if failed_columns == 0 else "VALIDATION_ERRORS"
        ),
    }


# --------------------------------------------------
# MAIN PIPELINE
# --------------------------------------------------

def main():

    print("\n" + "=" * 60)
    print("       HARVESTIQ MULTI-MONTH DATA PIPELINE")
    print("=" * 60)

    if not DATA_DIR.exists():

        print("ERROR: Data folder not found:", DATA_DIR)
        raise SystemExit(1)

    files = sorted(DATA_DIR.glob("*.csv"))

    if not files:

        print("ERROR: No monthly CSV files found.")
        raise SystemExit(1)

    print("Monthly files discovered:", len(files))

    monthly_results = []

    for data_file in files:

        try:

            result = process_month(data_file)
            monthly_results.append(result)

        except Exception as error:

            print("\nERROR processing", data_file.name)
            print(type(error).__name__ + ":", error)

            monthly_results.append({
                "file": data_file.name,
                "rows": 0,
                "columns_checked": 0,
                "passed_columns": 0,
                "failed_columns": 0,
                "failed_rows": 0,
                "unique_validation_failed_rows": 0,
                "loaded": 0,
                "set_aside": 0,
                "review_required": 0,
                "accounted_rows": 0,
                "duplicates": 0,
                "test_candidates": 0,
                "curcumin_review": 0,
                "status": "PROCESSING_ERROR",
            })

    # --------------------------------------------------
    # ANNUAL SUMMARY
    # --------------------------------------------------

    summary = pd.DataFrame(monthly_results)

    # --------------------------------------------------
    # GENERATE MONTHLY EXECUTION LOGS
    # --------------------------------------------------

    log_dir = BASE_DIR / "reports" / "run_logs"
    log_dir.mkdir(parents=True, exist_ok=True)

    for result in monthly_results:

        log_file = log_dir / (
            result["file"].replace(".csv", ".log")
        )

        log_content = f"""
HARVESTIQ MONTHLY PIPELINE RUN
==============================

Source file: {result["file"]}
Run timestamp: {pd.Timestamp.now()}

ROW COUNTS
----------
Source rows: {result["rows"]}
Loaded rows: {result["loaded"]}
Set-aside rows: {result["set_aside"]}
Review-required rows: {result["review_required"]}
Accounted rows: {result["accounted_rows"]}

VALIDATION
----------
Columns checked: {result["columns_checked"]}
Columns passed: {result["passed_columns"]}
Columns failed: {result["failed_columns"]}
Unique validation-failed rows: {result["unique_validation_failed_rows"]}

FINAL RESULT
------------
Status: {result["status"]}
"""

        log_file.write_text(
            log_content.strip() + "\n",
            encoding="utf-8"
        )

    print(f"Monthly execution logs saved: {log_dir}")

    summary_path = BASE_DIR / "reports" / "annual_summary.csv"
    summary_path.parent.mkdir(parents=True, exist_ok=True)

    summary.to_csv(
        summary_path,
        index=False,
    )

    print("\n" + "=" * 60)
    print("             ANNUAL PIPELINE SUMMARY")
    print("=" * 60)

    print("Files processed:", len(monthly_results))
    print("Total source rows:", int(summary["rows"].sum()))
    print("Total loaded:", int(summary["loaded"].sum()))
    print("Total set aside:", int(summary["set_aside"].sum()))

    print(
        "Total review required:",
        int(summary["review_required"].sum()),
    )

    print(
        "Total accounted rows:",
        int(summary["accounted_rows"].sum()),
    )

    print(
        "Total unique validation-failed rows:",
        int(summary["unique_validation_failed_rows"].sum()),
    )

    print(
        "Total duplicate rows:",
        int(summary["duplicates"].sum()),
    )

    print(
        "Total test candidates:",
        int(summary["test_candidates"].sum()),
    )

    print(
        "Total CURCUMIN review values:",
        int(summary["curcumin_review"].sum()),
    )

    print("\nMONTHLY RESULTS")

    print(
        summary[
            [
                "file",
                "rows",
                "passed_columns",
                "failed_columns",
                "unique_validation_failed_rows",
                "loaded",
                "set_aside",
                "review_required",
                "status",
            ]
        ].to_string(index=False)
    )

    print("\nAnnual report saved:", summary_path)
    print("Monthly reports saved:", REPORT_DIR)

    accounting_reconciles = (
        summary["rows"].sum()
        == summary["accounted_rows"].sum()
    )

    if not accounting_reconciles:

        print("\nERROR: Annual row accounting does not reconcile.")
        raise SystemExit(1)

    if (summary["status"] != "PASS").any():

        print("\nPIPELINE COMPLETED WITH VALIDATION ERRORS")
        print("Review monthly reports before accepting the data.")
        raise SystemExit(1)

    print("\nALL MONTHLY FILES PASSED COLUMN VALIDATION.")


if __name__ == "__main__":
    main()
