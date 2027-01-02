from pathlib import Path
import duckdb

folder = Path("sql/week3")
con = duckdb.connect()

files = sorted(folder.glob("*.sql"))

print("Testing", len(files), "SQL files\n")

for file in files:
    try:
        result = con.execute(file.read_text(encoding="utf-8")).fetchdf()
        print(f"PASS: {file.name} | Rows: {len(result)}")
    except Exception as e:
        print(f"FAIL: {file.name}")
        print("Error:", e)
