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

, monthly AS (
    SELECT
        date_trunc('month',
            try_strptime(trim(TXN_DATE), ['%d-%m-%Y','%d/%m/%y','%d/%m/%Y','%Y-%m-%d','%d-%b-%y','%d-%b-%Y'])
        ) AS month,
        trim(VARIETY) AS variety_raw,
        trim(GRADE) AS grade_raw,
        sum(CASE
            WHEN txn_type IN ('purchase', 'pur', 'kharid') THEN quantity
            WHEN txn_type IN ('sale', 'desp') THEN -quantity
            ELSE 0
        END) AS net_quantity
    FROM raw
    WHERE lower(trim(CROP_YEAR)) = 'old'
      AND txn_type IN ('purchase', 'pur', 'kharid', 'sale', 'desp')
      AND quantity IS NOT NULL
    GROUP BY 1, 2, 3
)
SELECT
    month,
    variety_raw,
    grade_raw,
    sum(net_quantity) OVER (
        PARTITION BY variety_raw, grade_raw
        ORDER BY month
        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
    ) AS old_crop_closing_stock_qtl
FROM monthly
ORDER BY month, variety_raw, grade_raw;
