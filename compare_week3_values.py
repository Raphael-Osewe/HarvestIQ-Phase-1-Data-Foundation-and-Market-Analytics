from pathlib import Path
import duckdb
import pandas as pd
import numpy as np

con = duckdb.connect()
sql_dir = Path("sql/week3")
csv_dir = Path("reports/week3")

checks = {
    "R12": ("R12_purchase_price.sql", "R12_purchase_price.csv"),
    "R13": ("R13_buyer_sale_price.sql", "R13_buyer_sale_price.csv"),
    "R14": ("R14_payment_delays.sql", "R14_payment_delays.csv"),
    "R16": ("R16_month_end_stock.sql", "R16_month_end_stock.csv"),
    "R18": ("R18_old_crop_stock.sql", "R18_old_crop_stock.csv"),
}

for name, (sql_file, csv_file) in checks.items():
    sql_df = con.execute(
        (sql_dir / sql_file).read_text(encoding="utf-8")
    ).fetchdf()

    py_df = pd.read_csv(csv_dir / csv_file)

    sql_df.columns = [c.upper() for c in sql_df.columns]

    for frame in (sql_df, py_df):
        if "MONTH" in frame.columns:
            frame["MONTH"] = pd.to_datetime(
                frame["MONTH"], errors="coerce"
            ).dt.strftime("%Y-%m")

    keys = {
        "R12": ["MONTH", "VARIETY_RAW", "GRADE_RAW"],
        "R13": ["PARTY_CODE", "VARIETY_RAW", "GRADE_RAW"],
        "R14": ["PARTY_CODE"],
        "R16": ["MONTH", "VARIETY_RAW", "GRADE_RAW"],
        "R18": ["MONTH", "VARIETY_RAW", "GRADE_RAW"],
    }[name]

    sql_df = sql_df.sort_values(keys).reset_index(drop=True)
    py_df = py_df.sort_values(keys).reset_index(drop=True)

    print(f"\n{name}:")
    if not sql_df[keys].equals(py_df[keys]):
        print("KEY MISMATCH")
        continue

    numeric_cols = [
        c for c in sql_df.columns
        if c not in keys and c in py_df.columns
        and pd.api.types.is_numeric_dtype(sql_df[c])
    ]

    all_match = True
    for col in numeric_cols:
        a = pd.to_numeric(sql_df[col], errors="coerce").to_numpy()
        b = pd.to_numeric(py_df[col], errors="coerce").to_numpy()
        match = np.allclose(a, b, rtol=1e-8, atol=1e-6, equal_nan=True)
        print(f"{col}: {'MATCH' if match else 'DIFFERENCE'}")
        all_match &= match

    print("OVERALL:", "MATCH" if all_match else "REVIEW REQUIRED")
