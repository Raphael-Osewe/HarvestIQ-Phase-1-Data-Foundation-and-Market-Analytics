import pandas as pd
from pathlib import Path

RAW_DIR = Path("data/raw")
CLEAN_DIR = Path("data/clean")
OUTPUT_DIR = Path("data/analytics")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

all_months = []
total_matched = 0
total_unmatched = 0

for clean_file in sorted(CLEAN_DIR.glob("*_clean.csv")):

    month = clean_file.stem.replace("_clean", "")
    raw_file = RAW_DIR / f"BTT_book_{month}.csv"

    if not raw_file.exists():
        raise FileNotFoundError(f"Missing raw file: {raw_file}")

    clean = pd.read_csv(clean_file)
    raw = pd.read_csv(raw_file, dtype={"MOBILE": "string"})

    # SOURCE_ROW is the original CSV row number.
    source_indices = clean["SOURCE_ROW"].astype(int) - 2

    if (source_indices < 0).any() or (source_indices >= len(raw)).any():
        raise ValueError(f"Invalid SOURCE_ROW in {clean_file.name}")

    matched_raw = raw.iloc[source_indices].reset_index(drop=True)

    # Verify every row before restoring the party code.
    clean_ids = clean["TXN_NO"].astype("string").str.strip()
    raw_ids = matched_raw["TXN_NO"].astype("string").str.strip()

    valid = clean_ids.eq(raw_ids)

    if not valid.all():
        print(f"\nMAPPING ERROR: {clean_file.name}")
        print("Mismatched rows:", int((~valid).sum()))
        raise ValueError("SOURCE_ROW and TXN_NO verification failed.")

    # Restore only the non-personal identifier.
    clean = clean.reset_index(drop=True)
    clean["PARTY_CODE"] = matched_raw["PARTY_CODE"].values

    # Explicitly exclude personal information.
    clean = clean.drop(
        columns=["PARTY_NAME", "MOBILE", "VILLAGE"],
        errors="ignore"
    )

    matched_count = int(clean["PARTY_CODE"].notna().sum())
    missing_count = int(clean["PARTY_CODE"].isna().sum())

    total_matched += matched_count
    total_unmatched += missing_count

    print(
        f"{month}: verified={len(clean)}, "
        f"party codes present={matched_count}, "
        f"missing={missing_count}"
    )

    all_months.append(clean)

result = pd.concat(all_months, ignore_index=True)

output_file = OUTPUT_DIR / "transactions_with_party_code.csv"
result.to_csv(output_file, index=False)

print("\n--- FINAL SUMMARY ---")
print("Total records:", len(result))
print("Party codes present:", total_matched)
print("Party codes missing:", total_unmatched)
print("Unique party codes:", result["PARTY_CODE"].nunique())
print("Output:", output_file)
print("Original clean files were not modified.")
