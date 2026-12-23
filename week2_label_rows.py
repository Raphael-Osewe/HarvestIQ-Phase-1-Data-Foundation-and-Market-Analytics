import duckdb

DB_PATH = "data/harvestiq.duckdb"

con = duckdb.connect(DB_PATH)

# Add the required Week 2 status column if it does not already exist.
con.execute("""
ALTER TABLE raw_transactions
ADD COLUMN IF NOT EXISTS status VARCHAR DEFAULT ''
""")

# Default valid rows to loaded.
con.execute("""
UPDATE raw_transactions
SET status = 'loaded'
""")

# Set aside test/demo records.
con.execute("""
UPDATE raw_transactions
SET status = 'set aside'
WHERE lower(coalesce(PARTY_NAME, '')) LIKE '%test%'
   OR lower(coalesce(PARTY_NAME, '')) LIKE '%demo%'
""")

# Set aside extra copies of exact duplicate transactions.
con.execute("""
UPDATE raw_transactions
SET status = 'set aside'
WHERE rowid IN (
    SELECT rowid
    FROM (
        SELECT
            rowid,
            ROW_NUMBER() OVER (
                PARTITION BY
                    TXN_NO,
                    TXN_DATE,
                    TYPE,
                    PARTY_CODE,
                    PARTY_NAME,
                    MOBILE,
                    VILLAGE,
                    VARIETY,
                    GRADE,
                    QTY,
                    UNIT,
                    RATE,
                    AMOUNT,
                    MARKET,
                    PAY_DATE,
                    REMARKS,
                    CROP_YEAR,
                    CURCUMIN
                ORDER BY rowid
            ) AS rn
        FROM raw_transactions
    )
    WHERE rn > 1
)
""")

# Create the required set-aside table with a written reason.
con.execute("""
CREATE OR REPLACE TABLE set_aside_transactions AS
WITH ranked AS (
    SELECT
        rowid AS raw_rowid,
        *,
        ROW_NUMBER() OVER (
            PARTITION BY
                TXN_NO,
                TXN_DATE,
                TYPE,
                PARTY_CODE,
                PARTY_NAME,
                MOBILE,
                VILLAGE,
                VARIETY,
                GRADE,
                QTY,
                UNIT,
                RATE,
                AMOUNT,
                MARKET,
                PAY_DATE,
                REMARKS,
                CROP_YEAR,
                CURCUMIN
            ORDER BY rowid
        ) AS rn
    FROM raw_transactions
)
SELECT
    raw_rowid,
    TXN_NO,
    _source_file,
    CASE
        WHEN lower(coalesce(PARTY_NAME, '')) LIKE '%test%'
          OR lower(coalesce(PARTY_NAME, '')) LIKE '%demo%'
        THEN 'Test/demo record identified in source data; excluded from production analysis.'
        WHEN rn > 1
        THEN 'Exact duplicate of another source transaction; duplicate copy set aside to prevent double counting.'
    END AS reason
FROM ranked
WHERE status = 'set aside'
""")

# Show all three required labels, including a zero count.
counts = con.execute("""
WITH labels(status) AS (
    VALUES
        ('loaded'),
        ('loaded with correction'),
        ('set aside')
)
SELECT
    labels.status,
    COUNT(raw_transactions.status) AS rows
FROM labels
LEFT JOIN raw_transactions
    ON raw_transactions.status = labels.status
GROUP BY labels.status
ORDER BY CASE labels.status
    WHEN 'loaded' THEN 1
    WHEN 'loaded with correction' THEN 2
    ELSE 3
END
""").fetchall()

for status, rows in counts:
    print(f"{status}: {rows}")

label_total = sum(rows for _, rows in counts)

raw_total = con.execute("""
SELECT COUNT(*)
FROM raw_transactions
""").fetchone()[0]

blank_statuses = con.execute("""
SELECT COUNT(*)
FROM raw_transactions
WHERE status IS NULL OR trim(status) = ''
""").fetchone()[0]

set_aside_rows = con.execute("""
SELECT COUNT(*)
FROM set_aside_transactions
""").fetchone()[0]

blank_reasons = con.execute("""
SELECT COUNT(*)
FROM set_aside_transactions
WHERE reason IS NULL OR trim(reason) = ''
""").fetchone()[0]

print(f"Label total: {label_total}")
print(f"Raw total: {raw_total}")
print(f"Blank statuses: {blank_statuses}")
print(f"Set-aside rows: {set_aside_rows}")
print(f"Blank set-aside reasons: {blank_reasons}")

con.close()
