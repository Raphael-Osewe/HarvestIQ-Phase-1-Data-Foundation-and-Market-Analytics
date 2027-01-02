from pathlib import Path
import pandas as pd
import numpy as np

BASE = Path(".")
DATA = BASE / "data/analytics/transactions_with_party_code.csv"
OUT = BASE / "reports/week3"
OUT.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(DATA)

# Standardise dates and transaction labels.
for col in ["TXN_DATE", "PAY_DATE"]:
    values = df[col].astype("string").str.strip()

    iso_mask = values.str.match(r"^\d{4}-\d{2}-\d{2}$")

    parsed = pd.Series(
        pd.NaT, index=df.index, dtype="datetime64[ns]"
    )

    parsed.loc[iso_mask] = pd.to_datetime(
        values.loc[iso_mask],
        format="%Y-%m-%d",
        errors="coerce"
    )

    parsed.loc[~iso_mask] = pd.to_datetime(
        values.loc[~iso_mask],
        format="mixed",
        dayfirst=True,
        errors="coerce"
    )

    df[col] = parsed

df["TYPE_NORMALIZED"] = (
    df["TYPE"].astype("string").str.strip().str.lower()
)

purchase_types = ["purchase", "pur", "kharid"]
sale_types = ["sale", "desp"]

df["TXN_CLASS"] = np.select(
    [
        df["TYPE_NORMALIZED"].isin(purchase_types),
        df["TYPE_NORMALIZED"].isin(sale_types)
    ],
    ["PURCHASE", "SALE"],
    default="UNKNOWN"
)

# Convert per-kg rates to per-quintal rates.
df["RATE_ORIGINAL"] = pd.to_numeric(df["RATE"], errors="coerce")
df["RATE_QTL"] = np.where(
    df["RATE_ORIGINAL"] < 300,
    df["RATE_ORIGINAL"] * 100,
    df["RATE_ORIGINAL"]
)

df["QTY"] = pd.to_numeric(df["QTY"], errors="coerce")
df["AMOUNT"] = pd.to_numeric(df["AMOUNT"], errors="coerce")

df["MONTH"] = df["TXN_DATE"].dt.to_period("M").astype("string")
df["PAYMENT_DAYS"] = (df["PAY_DATE"] - df["TXN_DATE"]).dt.days

# Keep source classifications visible.
df["VARIETY_RAW"] = df["VARIETY"].astype("string").str.strip()
df["GRADE_RAW"] = df["GRADE"].astype("string").str.strip()

# R12: Purchase price by month, variety and grade.
purchase = df[
    (df["TXN_CLASS"] == "PURCHASE") &
    df["TXN_DATE"].notna() &
    df["QTY"].gt(0) &
    df["RATE_QTL"].notna()
].copy()

r12 = purchase.groupby(
    ["MONTH", "VARIETY_RAW", "GRADE_RAW"],
    dropna=False
).apply(
    lambda x: pd.Series({
        "transaction_count": len(x),
        "total_quantity_qtl": x["QTY"].sum(),
        "weighted_purchase_rate_qtl": (
            (x["RATE_QTL"] * x["QTY"]).sum() / x["QTY"].sum()
        )
    }),
    include_groups=False
).reset_index()

r12.to_csv(OUT / "R12_purchase_price.csv", index=False)

# R13: Average sale price by buyer and raw product classification.
sales = df[
    (df["TXN_CLASS"] == "SALE") &
    df["PARTY_CODE"].notna() &
    df["QTY"].gt(0) &
    df["RATE_QTL"].notna()
].copy()

r13 = sales.groupby(
    ["PARTY_CODE", "VARIETY_RAW", "GRADE_RAW"],
    dropna=False
).apply(
    lambda x: pd.Series({
        "transaction_count": len(x),
        "total_quantity_qtl": x["QTY"].sum(),
        "weighted_sale_rate_qtl": (
            (x["RATE_QTL"] * x["QTY"]).sum() / x["QTY"].sum()
        )
    }),
    include_groups=False
).reset_index()

r13.to_csv(OUT / "R13_buyer_sale_price.csv", index=False)

# R14: Payment delays. Missing payment dates remain excluded.
paid_sales = sales[
    sales["TXN_DATE"].notna() &
    sales["PAY_DATE"].notna()
].copy()

paid_sales = paid_sales[
    paid_sales["PAYMENT_DAYS"] >= 0
]

r14 = paid_sales.groupby("PARTY_CODE").agg(
    transaction_count=("TXN_NO", "count"),
    average_payment_days=("PAYMENT_DAYS", "mean"),
    maximum_payment_days=("PAYMENT_DAYS", "max"),
    minimum_payment_days=("PAYMENT_DAYS", "min")
).reset_index()

r14.to_csv(OUT / "R14_payment_delays.csv", index=False)

# R15: Cannot calculate without public arrivals and modal-price data.
pd.DataFrame([{
    "measure": "Weekly Erode arrivals and prices",
    "status": "BLOCKED - public market data not supplied",
    "required_inputs": "Date, Erode arrivals, modal price"
}]).to_csv(OUT / "R15_market_data_status.csv", index=False)

# R16: Month-end stock, calculated cumulatively.
stock = df[
    df["TXN_CLASS"].isin(["PURCHASE", "SALE"]) &
    df["TXN_DATE"].notna() &
    df["QTY"].notna()
].copy()

stock["MONTH"] = stock["TXN_DATE"].dt.to_period("M")
stock["SIGNED_QTY"] = np.where(
    stock["TXN_CLASS"] == "PURCHASE",
    stock["QTY"],
    -stock["QTY"]
)

monthly = stock.groupby(
    ["MONTH", "VARIETY_RAW", "GRADE_RAW"],
    dropna=False
)["SIGNED_QTY"].sum().reset_index()

months = sorted(stock["MONTH"].dropna().unique())
products = monthly[["VARIETY_RAW", "GRADE_RAW"]].drop_duplicates()

grid = pd.MultiIndex.from_product(
    [months, products.index],
    names=["MONTH", "PRODUCT_INDEX"]
).to_frame(index=False)

grid = grid.merge(
    products.reset_index().rename(columns={"index": "PRODUCT_INDEX"}),
    on="PRODUCT_INDEX"
)

grid = grid.merge(
    monthly,
    on=["MONTH", "VARIETY_RAW", "GRADE_RAW"],
    how="left"
)

grid["SIGNED_QTY"] = grid["SIGNED_QTY"].fillna(0)

grid = grid.sort_values(
    ["VARIETY_RAW", "GRADE_RAW", "MONTH"]
)

grid["CLOSING_STOCK_QTL"] = grid.groupby(
    ["VARIETY_RAW", "GRADE_RAW"]
)["SIGNED_QTY"].cumsum()

grid.drop(
    columns=["SIGNED_QTY", "PRODUCT_INDEX"]
).to_csv(OUT / "R16_month_end_stock.csv", index=False)

# R17: Requires Erode benchmark prices for purchase months.
pd.DataFrame([{
    "measure": "Gain from holding after holding cost",
    "status": "BLOCKED - Erode historical benchmark prices not supplied",
    "holding_cost_per_qtl_per_month": 90,
    "polishing_cost_per_qtl_once": 150
}]).to_csv(OUT / "R17_holding_gain_status.csv", index=False)

# R18: Explicit Old classification only; do not infer crop year.
old = df[
    df["CROP_YEAR"].astype("string").str.strip().str.lower().eq("old") &
    df["TXN_CLASS"].isin(["PURCHASE", "SALE"]) &
    df["TXN_DATE"].notna() &
    df["QTY"].notna()
].copy()

old["MONTH"] = old["TXN_DATE"].dt.to_period("M")
old["SIGNED_QTY"] = np.where(
    old["TXN_CLASS"] == "PURCHASE",
    old["QTY"],
    -old["QTY"]
)

r18 = old.groupby(
    ["MONTH", "VARIETY_RAW", "GRADE_RAW"],
    dropna=False
)["SIGNED_QTY"].sum().reset_index()

r18 = r18.sort_values(["VARIETY_RAW", "GRADE_RAW", "MONTH"])
r18["OLD_CROP_CLOSING_STOCK_QTL"] = r18.groupby(
    ["VARIETY_RAW", "GRADE_RAW"]
)["SIGNED_QTY"].cumsum()

r18.drop(columns="SIGNED_QTY").to_csv(
    OUT / "R18_old_crop_stock.csv", index=False
)

# Row counts and status register.
register = pd.DataFrame([
    ["R12", "Purchase price", len(r12), "Calculated; market comparison pending"],
    ["R13", "Buyer sale price", len(r13), "Calculated for records with buyer codes"],
    ["R14", "Payment delays", len(r14), "Calculated for paid sales with valid dates"],
    ["R15", "Weekly arrivals and prices", 0, "Blocked: public market data missing"],
    ["R16", "Month-end stock", len(grid), "Calculated; raw variety/grade categories retained"],
    ["R17", "Holding gain", 0, "Blocked: Erode benchmark prices missing"],
    ["R18", "Old-crop stock", len(r18), "Explicit Old labels only"]
], columns=["Requirement", "Measure", "Result_rows", "Status"])

register.to_csv(OUT / "measure_register.csv", index=False)

print("\nWEEK 3 MEASURE REGISTER")
print(register.to_string(index=False))
print("\nOutput folder:", OUT)
print("\nOriginal clean data has not been modified.")
