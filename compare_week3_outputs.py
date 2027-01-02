from pathlib import Path
import duckdb
import pandas as pd

con = duckdb.connect()
sql_folder = Path("sql/week3")
csv_folder = Path("reports/week3")

checks = {
    "R12_purchase_price.sql": "R12_purchase_price.csv",
    "R13_buyer_sale_price.sql": "R13_buyer_sale_price.csv",
    "R14_payment_delays.sql": "R14_payment_delays.csv",
    "R16_month_end_stock.sql": "R16_month_end_stock.csv",
    "R18_old_crop_stock.sql": "R18_old_crop_stock.csv",
}

for sql_file, csv_file in checks.items():
    sql_df = con.execute(
        (sql_folder / sql_file).read_text(encoding="utf-8")
    ).fetchdf()
    py_df = pd.read_csv(csv_folder / csv_file)

    print(f"\n{sql_file}")
    print("SQL rows:", len(sql_df))
    print("Python rows:", len(py_df))
