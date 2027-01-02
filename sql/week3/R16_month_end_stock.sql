WITH raw AS (
    SELECT *,
        lower(trim(TYPE)) AS txn_type,
        try_cast(QTY AS DOUBLE) AS quantity,
        coalesce(
            try_strptime(trim(TXN_DATE), '%Y-%m-%d'),
            try_strptime(trim(TXN_DATE), '%d-%m-%Y'),
            try_strptime(trim(TXN_DATE), '%d/%m/%y'),
            try_strptime(trim(TXN_DATE), '%d/%m/%Y'),
            try_strptime(trim(TXN_DATE), '%d-%b-%y'),
            try_strptime(trim(TXN_DATE), '%d-%b-%Y')
        ) AS transaction_date
    FROM read_csv_auto(
        'data/analytics/transactions_with_party_code.csv',
        header=true
    )
),
monthly AS (
    SELECT
        date_trunc('month', transaction_date) AS month,
        trim(VARIETY) AS variety_raw,
        trim(GRADE) AS grade_raw,
        sum(
            CASE
                WHEN txn_type IN ('purchase', 'pur', 'kharid')
                    THEN quantity
                WHEN txn_type IN ('sale', 'desp')
                    THEN -quantity
                ELSE 0
            END
        ) AS net_quantity
    FROM raw
    WHERE txn_type IN ('purchase', 'pur', 'kharid', 'sale', 'desp')
      AND transaction_date IS NOT NULL
      AND quantity IS NOT NULL
    GROUP BY 1, 2, 3
),
months AS (
    SELECT DISTINCT month FROM monthly
),
products AS (
    SELECT DISTINCT variety_raw, grade_raw FROM monthly
),
grid AS (
    SELECT
        m.month,
        p.variety_raw,
        p.grade_raw
    FROM months m
    CROSS JOIN products p
),
filled AS (
    SELECT
        g.month,
        g.variety_raw,
        g.grade_raw,
        coalesce(m.net_quantity, 0) AS net_quantity
    FROM grid g
    LEFT JOIN monthly m
      ON g.month = m.month
     AND g.variety_raw IS NOT DISTINCT FROM m.variety_raw
     AND g.grade_raw IS NOT DISTINCT FROM m.grade_raw
)
SELECT
    month,
    variety_raw,
    grade_raw,
    sum(net_quantity) OVER (
        PARTITION BY variety_raw, grade_raw
        ORDER BY month
        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
    ) AS closing_stock_qtl
FROM filled
ORDER BY month, variety_raw, grade_raw;
