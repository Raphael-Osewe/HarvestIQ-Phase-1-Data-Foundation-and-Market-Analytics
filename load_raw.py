import csv
import hashlib
from pathlib import Path
import duckdb

RAW_DIR = Path("data/raw")
DB_PATH = Path("data/harvestiq.duckdb")
LOG_PATH = Path("data/load_log.csv")

def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()

def count_csv_data_rows(path: Path) -> int:
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)
        next(reader, None)  # skip header
        return sum(1 for _ in reader)

files = sorted(RAW_DIR.glob("*.csv"))
if len(files) != 12:
    print(f"Warning: Expected 12 CSV files in {RAW_DIR}, found {len(files)}.")

con = duckdb.connect(str(DB_PATH))
con.execute("DROP TABLE IF EXISTS raw_transactions")

log_rows = []
for i, file_path in enumerate(files):
    checksum_before = sha256_file(file_path)
    file_rows = count_csv_data_rows(file_path)

    if i == 0:
        con.execute("""
            CREATE TABLE raw_transactions AS
            SELECT *, ? AS _source_file
            FROM read_csv_auto(?, all_varchar=true, header=true)
        """, [file_path.name, str(file_path)])
    else:
        con.execute("""
            INSERT INTO raw_transactions
            SELECT *, ? AS _source_file
            FROM read_csv_auto(?, all_varchar=true, header=true)
        """, [file_path.name, str(file_path)])

    loaded_rows = con.execute(
        "SELECT COUNT(*) FROM raw_transactions WHERE _source_file = ?",
        [file_path.name]
    ).fetchone()[0]

    set_aside_rows = file_rows - loaded_rows
    diff = file_rows - (loaded_rows + set_aside_rows)
    checksum_after = sha256_file(file_path)

    log_rows.append({
        "file_name": file_path.name,
        "file_rows": file_rows,
        "loaded_rows": loaded_rows,
        "set_aside_rows": set_aside_rows,
        "difference": diff,
        "checksum_before": checksum_before,
        "checksum_after": checksum_after,
        "checksum_match": checksum_before == checksum_after,
    })

con.close()

with LOG_PATH.open("w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=log_rows[0].keys())
    writer.writeheader()
    writer.writerows(log_rows)

print(f"Done! Processed {len(files)} files. Load log saved to {LOG_PATH}")
for r in log_rows:
    print(f"{r['file_name']}: file={r['file_rows']} loaded={r['loaded_rows']} diff={r['difference']} match={r['checksum_match']}")
