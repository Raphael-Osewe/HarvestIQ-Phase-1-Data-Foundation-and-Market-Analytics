from pathlib import Path
import pandas as pd

RAW_DIR = Path("data/raw")
OUTPUT_DIR = Path("reports/quality")

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

monthly_reports = []

for file in sorted(RAW_DIR.glob("BTT_book_*.csv")):

    df = pd.read_csv(file)

    if "CURCUMIN" not in df.columns:
        print(f"SKIPPED: {file.name} - CURCUMIN column missing")
        continue

    cur = df["CURCUMIN"].astype("string").str.strip()

    if "REMARKS" in df.columns:
        remarks = df["REMARKS"].astype("string").str.strip()
    else:
        remarks = pd.Series("", index=df.index, dtype="string")

    # Identify missing values
    missing = cur.isna() | cur.eq("").fillna(False)

    # Identify numeric CURCUMIN values, including percentage strings
    numeric_pattern = r"\d+(?:\.\d+)?\s*%?"
    numeric_value = cur.str.fullmatch(numeric_pattern, na=False)

    # Identify missing values with numeric CURCUMIN in remarks
    numeric_remark = remarks.str.contains(
        r"(?i)\bcurcumin\s*[:=-]?\s*\d+(?:\.\d+)?\s*%?",
        regex=True,
        na=False,
    )

    recoverable = missing & numeric_remark
    unresolved_missing = missing & ~numeric_remark

    qualitative_high = cur.str.fullmatch(
        r"(?i)high",
        na=False,
    )

    other_invalid = ~(
        missing | numeric_value | qualitative_high
    )

    report = {
        "MONTH": file.stem.replace("BTT_book_", ""),
        "SOURCE_FILE": file.name,
        "TOTAL_RECORDS": len(df),
        "NUMERIC_CURCUMIN": int(numeric_value.sum()),
        "MISSING_TOTAL": int(missing.sum()),
        "RECOVERABLE_FROM_REMARKS": int(recoverable.sum()),
        "MISSING_WITHOUT_MEASUREMENT": int(unresolved_missing.sum()),
        "QUALITATIVE_HIGH": int(qualitative_high.sum()),
        "OTHER_INVALID_VALUES": int(other_invalid.sum()),
    }

    monthly_reports.append(report)

    print(
        f"Processed {file.name}: "
        f"{len(df)} records"
    )

result = pd.DataFrame(monthly_reports)

# Add an annual total
numeric_columns = [
    "TOTAL_RECORDS",
    "NUMERIC_CURCUMIN",
    "MISSING_TOTAL",
    "RECOVERABLE_FROM_REMARKS",
    "MISSING_WITHOUT_MEASUREMENT",
    "QUALITATIVE_HIGH",
    "OTHER_INVALID_VALUES",
]

total_row = {
    "MONTH": "TOTAL",
    "SOURCE_FILE": "ALL_MONTHS",
}

for column in numeric_columns:
    total_row[column] = int(result[column].sum())

result = pd.concat(
    [result, pd.DataFrame([total_row])],
    ignore_index=True,
)

output_file = OUTPUT_DIR / "curcumin_quality_report.csv"

result.to_csv(output_file, index=False)

print("\n" + "=" * 60)
print("CURCUMIN DATA QUALITY REPORT")
print("=" * 60)

print(result.to_string(index=False))

print("\nReport saved:", output_file)
print("\nOriginal source files were not modified.")
