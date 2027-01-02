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
    strftime(try_strptime(trim(TXN_DATE), ['%d-%m-%Y','%d/%m/%y','%d/%m/%Y','%Y-%m-%d','%d-%b-%y','%d-%b-%Y']), '%Y-%m') AS month,
    trim(VARIETY) AS variety_raw,
    trim(GRADE) AS grade_raw,
    count(*) AS transaction_count,
    sum(quantity) AS total_quantity_qtl,
    sum(quantity * rate_qtl) / nullif(sum(quantity), 0) AS weighted_purchase_rate_qtl
FROM raw
WHERE txn_type IN ('purchase', 'pur', 'kharid')
  AND quantity > 0 AND rate_qtl IS NOT NULL
GROUP BY 1, 2, 3
ORDER BY 1, 2, 3;
