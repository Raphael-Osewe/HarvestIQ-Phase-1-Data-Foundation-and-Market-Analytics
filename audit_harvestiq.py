from pathlib import Path
import csv
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
REPORTS = ROOT / "reports"
WEEK3 = REPORTS / "week3"
LOG_DIR = REPORTS / "run_logs"
ANNUAL = REPORTS / "annual_summary.csv"

PASS = []
WARN = []
FAIL = []

def ok(message):
    PASS.append(message)

def warn(message):
    WARN.append(message)

def fail(message):
    FAIL.append(message)

def read_csv(path):
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        return reader.fieldnames or [], list(reader)

print("=" * 68)
print("HARVESTIQ AUTOMATED FINAL AUDIT")
print("=" * 68)
print(f"Project: {ROOT}")
print()

# 1. Required analytical outputs
required_outputs = {
    "R12_purchase_price.csv": ["MONTH", "VARIETY_RAW", "GRADE_RAW", "transaction_count", "total_quantity_qtl", "weighted_purchase_rate_qtl"],
    "R13_buyer_sale_price.csv": ["PARTY_CODE", "VARIETY_RAW", "GRADE_RAW", "transaction_count", "total_quantity_qtl", "weighted_sale_rate_qtl"],
    "R14_payment_delays.csv": ["PARTY_CODE", "transaction_count", "average_payment_days", "maximum_payment_days", "minimum_payment_days"],
    "R16_month_end_stock.csv": ["MONTH", "VARIETY_RAW", "GRADE_RAW", "CLOSING_STOCK_QTL"],
    "R18_old_crop_stock.csv": ["MONTH", "VARIETY_RAW", "GRADE_RAW", "OLD_CROP_CLOSING_STOCK_QTL"],
}

print("[1/6] Analytical output files")
for filename, expected_columns in required_outputs.items():
    path = WEEK3 / filename
    if not path.exists():
        fail(f"Missing output: reports/week3/{filename}")
        continue
    try:
        columns, rows = read_csv(path)
        missing = [c for c in expected_columns if c not in columns]
        if missing:
            fail(f"{filename}: missing columns {missing}")
        else:
            ok(f"{filename}: present, {len(rows)} rows, required columns found")
    except Exception as exc:
        fail(f"{filename}: could not read ({exc})")

# 2. Market outputs
print("\n[2/6] Market analytics files")
market_files = [
    ROOT / "data/analytics/market/erode_weekly.csv",
    ROOT / "data/analytics/market/nizamabad_weekly.csv",
]
market_required = ["Week Start", "Market", "weekly_arrivals_mt", "avg_daily_modal_price", "reported_days"]
for path in market_files:
    if not path.exists():
        fail(f"Missing market file: {path.relative_to(ROOT)}")
        continue
    try:
        columns, rows = read_csv(path)
        missing = [c for c in market_required if c not in columns]
        if missing:
            fail(f"{path.name}: missing columns {missing}")
        else:
            ok(f"{path.name}: present, {len(rows)} weekly rows")
    except Exception as exc:
        fail(f"{path.name}: could not read ({exc})")

# 3. Annual summary and row accounting
print("\n[3/6] Annual processing summary")
if not ANNUAL.exists():
    fail("Missing reports/annual_summary.csv")
else:
    try:
        columns, rows = read_csv(ANNUAL)
        required = ["file", "rows", "loaded", "set_aside", "review_required"]
        missing = [c for c in required if c not in columns]
        if missing:
            fail(f"annual_summary.csv missing columns: {missing}")
        else:
            if len(rows) != 12:
                fail(f"Annual summary contains {len(rows)} rows; expected 12 monthly files")
            else:
                ok("Annual summary contains 12 monthly records")

            bad_accounting = []
            for i, row in enumerate(rows, start=1):
                try:
                    source = int(float(row["rows"]))
                    loaded = int(float(row["loaded"]))
                    aside = int(float(row["set_aside"]))
                    review = int(float(row["review_required"]))
                    if source != loaded + aside + review:
                        bad_accounting.append((i, source, loaded, aside, review))
                except (TypeError, ValueError):
                    bad_accounting.append((i, "non-numeric counts"))
            if bad_accounting:
                fail(f"Row accounting mismatch in annual summary rows: {bad_accounting}")
            else:
                ok("Monthly row accounting balances: source = loaded + set aside + review")

            if "status" in columns:
                statuses = sorted(set((r.get("status") or "").strip() for r in rows))
                non_pass = [s for s in statuses if s.upper() not in ("PASS", "PASSED")]
                if non_pass:
                    warn("Monthly validation statuses are not all PASS: " + ", ".join(non_pass))
                else:
                    ok("All monthly validation statuses report PASS")
            else:
                warn("Annual summary has no status column; validation state not independently summarized")
    except Exception as exc:
        fail(f"Could not inspect annual summary: {exc}")

# 4. Twelve monthly logs
print("\n[4/6] Monthly run logs")
logs = sorted(LOG_DIR.glob("*.log")) if LOG_DIR.exists() else []
if len(logs) != 12:
    fail(f"Found {len(logs)} monthly .log files; expected 12")
else:
    ok("Exactly 12 monthly log files found")

empty_logs = [p.name for p in logs if p.stat().st_size == 0]
if empty_logs:
    fail("Empty monthly logs: " + ", ".join(empty_logs))
elif logs:
    ok("All monthly logs are non-empty")

# Check log count information without assuming exact formatting.
for path in logs:
    content = path.read_text(encoding="utf-8", errors="replace").lower()
    has_count = any(token in content for token in ("loaded", "set_aside", "set aside", "review_required", "review required"))
    has_validation = any(token in content for token in ("validation", "status"))
    if not has_count or not has_validation:
        warn(f"{path.name}: could not identify both row-count and validation information")

# 5. Privacy scan of dashboard-facing outputs only
print("\n[5/6] Privacy scan of dashboard-facing outputs")
privacy_targets = [
    *WEEK3.glob("*.csv"),
    ANNUAL,
    *market_files,
]
# Detect likely Indian mobile numbers and common personal-name/phone column headers.
phone_pattern = re.compile(r"(?<!\d)(?:\+91[\s-]?)?[6-9]\d{9}(?!\d)")
sensitive_headers = {"party_name", "mobile", "phone", "farmer_name", "village", "address"}
privacy_findings = []

for path in privacy_targets:
    if not path.exists() or path.suffix.lower() != ".csv":
        continue
    try:
        columns, rows = read_csv(path)
        sensitive = [c for c in columns if c.strip().lower() in sensitive_headers]
        if sensitive:
            privacy_findings.append(f"{path.name}: sensitive columns {sensitive}")
        for row_num, row in enumerate(rows, start=2):
            for value in row.values():
                if value and phone_pattern.search(str(value)):
                    privacy_findings.append(f"{path.name}: phone-like value detected at data row {row_num}")
                    break
    except Exception as exc:
        warn(f"Privacy scan skipped {path.name}: {exc}")

if privacy_findings:
    fail("Potential privacy exposure detected: " + " | ".join(privacy_findings[:10]))
else:
    ok("No obvious farmer-name/mobile columns or phone-like values found in scanned dashboard CSVs")

# 6. Existing SQL validation script
print("\n[6/6] SQL validation")
validator = ROOT / "validate_week3_sql.py"
if not validator.exists():
    warn("validate_week3_sql.py not found; SQL comparison was not run")
else:
    try:
        result = subprocess.run(
            [sys.executable, str(validator)],
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=180,
        )
        print(result.stdout.strip())
        if result.stderr.strip():
            print("Validator stderr:")
            print(result.stderr.strip())
        if result.returncode == 0:
            ok("SQL validation script completed successfully")
        else:
            fail(f"SQL validation script exited with code {result.returncode}")
    except Exception as exc:
        fail(f"Could not run SQL validation: {exc}")

print("\n" + "=" * 68)
print("AUDIT SUMMARY")
print("=" * 68)
for item in PASS:
    print(f"PASS  {item}")
for item in WARN:
    print(f"WARN  {item}")
for item in FAIL:
    print(f"FAIL  {item}")

print()
print(f"PASS: {len(PASS)} | WARN: {len(WARN)} | FAIL: {len(FAIL)}")
if FAIL:
    print("RESULT: NOT READY — fix FAIL items before client sign-off.")
    sys.exit(1)
elif WARN:
    print("RESULT: REVIEW REQUIRED — warnings are shown above.")
    sys.exit(0)
else:
    print("RESULT: CHECKS PASSED — still review documented business limitations.")
    sys.exit(0)
