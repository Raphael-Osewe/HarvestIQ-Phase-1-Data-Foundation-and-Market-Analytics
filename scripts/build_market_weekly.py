import pandas as pd
from pathlib import Path

# Project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Raw Agmarknet files
ERODE_FILE = BASE_DIR / "data/raw/agmarknet/erode_turmeric_arrivals.csv"
NIZAMABAD_FILE = BASE_DIR / "data/raw/agmarknet/nizamabad_turmeric_arrivals.csv"

# Output directory
OUTPUT_DIR = BASE_DIR / "data/analytics/market"

def load_market_data(file_path):
    """Load and validate an Agmarknet daily price-arrival CSV."""

    df = pd.read_csv(file_path, header=1)

    # Convert numeric columns
    df["Arrival Quantity"] = pd.to_numeric(
        df["Arrival Quantity"].astype(str).str.replace(",", "", regex=False)
    )

    df["Modal Price"] = pd.to_numeric(
        df["Modal Price"].astype(str).str.replace(",", "", regex=False)
    )

    # Convert arrival date
    df["Arrival Date"] = pd.to_datetime(
        df["Arrival Date"],
        dayfirst=True,
        errors="coerce"
    )

    return df

def build_weekly_data(df, include_variety=False):
    """Aggregate daily market data into weekly market-level data."""

    # Monday-Sunday reporting week
    df["Week Start"] = (
        df["Arrival Date"].dt.to_period("W-SUN").dt.start_time
    )

    # Grouping dimensions
    group_columns = ["Market", "Week Start"]

    if include_variety:
        group_columns.append("Variety")

    # Weekly aggregation
    weekly = (
        df.groupby(group_columns)
        .agg(
            weekly_arrivals_mt=("Arrival Quantity", "sum"),
            avg_daily_modal_price=("Modal Price", "mean"),
            reported_days=("Arrival Date", "nunique")
        )
        .reset_index()
    )

    return weekly

def main():
    # Load source files
    erode_df = load_market_data(ERODE_FILE)
    nizamabad_df = load_market_data(NIZAMABAD_FILE)

    # Build weekly datasets
    erode_weekly = build_weekly_data(erode_df)
    nizamabad_weekly = build_weekly_data(
        nizamabad_df,
        include_variety=True
    )

    # Create output directory
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # Save weekly datasets
    erode_weekly.to_csv(
        OUTPUT_DIR / "erode_weekly.csv",
        index=False
    )

    nizamabad_weekly.to_csv(
        OUTPUT_DIR / "nizamabad_weekly.csv",
        index=False
    )

    print("Weekly market datasets created successfully!")
    print(f"Erode weekly groups: {len(erode_weekly)}")
    print(f"Nizamabad weekly groups: {len(nizamabad_weekly)}")


if __name__ == "__main__":
    main()