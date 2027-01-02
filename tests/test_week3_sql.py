from pathlib import Path
import duckdb
import pytest

ROOT = Path(__file__).resolve().parents[1]
SQL_DIR = ROOT / "sql" / "week3"

@pytest.mark.parametrize("filename", [
    "R12_purchase_price.sql",
    "R13_buyer_sale_price.sql",
    "R14_payment_delays.sql",
    "R15_weekly_arrivals_prices.sql",
    "R16_month_end_stock.sql",
    "R17_holding_gain.sql",
    "R18_old_crop_stock.sql",
])
def test_week3_sql_executes(filename):
    con = duckdb.connect()
    try:
        query = (SQL_DIR / filename).read_text(encoding="utf-8")
        result = con.execute(query).fetchdf()
        assert not result.empty
    finally:
        con.close()
