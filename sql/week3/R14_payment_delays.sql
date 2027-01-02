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

, dated AS (
    SELECT *,
        coalesce(
            try_strptime(trim(TXN_DATE), '%d-%m-%Y'),
            try_strptime(trim(TXN_DATE), '%d/%m/%y'),
            try_strptime(trim(TXN_DATE), '%d/%m/%Y'),
            try_strptime(trim(TXN_DATE), '%Y-%m-%d'),
            try_strptime(trim(TXN_DATE), '%d-%b-%y'),
            try_strptime(trim(TXN_DATE), '%d-%b-%Y')
        ) AS transaction_date,
        coalesce(
            try_strptime(trim(PAY_DATE), '%d-%m-%Y'),
            try_strptime(trim(PAY_DATE), '%d/%m/%y'),
            try_strptime(trim(PAY_DATE), '%d/%m/%Y'),
            try_strptime(trim(PAY_DATE), '%Y-%m-%d'),
            try_strptime(trim(PAY_DATE), '%d-%b-%y'),
            try_strptime(trim(PAY_DATE), '%d-%b-%Y')
        ) AS payment_date
    FROM raw
)
SELECT
    trim(PARTY_CODE) AS party_code,
    count(*) AS transaction_count,
    avg(date_diff('day', transaction_date, payment_date)) AS average_payment_days,
    max(date_diff('day', transaction_date, payment_date)) AS maximum_payment_days,
    min(date_diff('day', transaction_date, payment_date)) AS minimum_payment_days
FROM dated
WHERE txn_type IN ('sale', 'desp')
  AND PARTY_CODE IS NOT NULL
  AND transaction_date IS NOT NULL
  AND payment_date IS NOT NULL
  AND quantity > 0
  AND rate_qtl IS NOT NULL
  AND payment_date >= transaction_date
GROUP BY 1
ORDER BY 1;
