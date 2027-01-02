-- R15: Erode weekly arrivals and modal prices
-- Coverage is partial: source observations begin on 2026-03-25.
-- Weekly arrivals are sums of reported daily arrivals.
-- Prices are averages of observed daily modal prices.
-- Missing reporting days are not treated as zero arrivals.

SELECT
    Market AS market,
    CAST("Week Start" AS DATE) AS week_start,
    weekly_arrivals_mt,
    avg_daily_modal_price,
    reported_days,
    'PARTIAL' AS coverage_status,
    'Erode data available from 2026-03-25 to 2026-11-30; '
        || 'earlier observations unavailable' AS coverage_note
FROM read_csv_auto(
    'data/analytics/market/erode_weekly.csv',
    header = true
)
ORDER BY market, week_start;