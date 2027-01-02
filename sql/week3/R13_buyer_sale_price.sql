WITH raw AS (
    SELECT *,
        lower(trim(TYPE)) AS txn_type,
        try_cast(QTY AS DOUBLE) AS quantity,
        try_cast(RATE AS DOUBLE) AS original_rate,
        CASE
            WHEN try_cast(RATE AS DOUBLE) < 300
            THEN try_cast(RATE AS DOUBLE) * 100
            ELSE try_cast(RATE AS DOUBLE)
        END AS rate_qtl
    FROM read_csv_auto('data/analytics/transactions_with_party_code.csv', header=true)
)

SELECT
    trim(PARTY_CODE) AS party_code,
    trim(VARIETY) AS variety_raw,
    trim(GRADE) AS grade_raw,
    count(*) AS transaction_count,
    sum(quantity) AS total_quantity_qtl,
    sum(quantity * rate_qtl) / nullif(sum(quantity), 0) AS weighted_sale_rate_qtl
FROM raw
WHERE txn_type IN ('sale', 'desp')
  AND PARTY_CODE IS NOT NULL
  AND quantity > 0
  AND rate_qtl IS NOT NULL
GROUP BY 1, 2, 3
ORDER BY 1, 2, 3;
