# HarvestIQ — Week 3 Measure Definitions

## Data source and conventions

Primary transaction analytics input:

`data/analytics/transactions_with_party_code.csv`

The analytics dataset contains party codes but excludes farmer and buyer names, mobile numbers and village details.

Public market data source:

`data/raw/agmarknet/`

Processed market analytics outputs:

`data/analytics/market/`

Quantity in transaction analytics is expressed in quintals (Qtl). Rates below ₹300 are treated as per-kg rates and multiplied by 100 to convert to ₹/Qtl.

Transaction classifications:
- Purchase, PUR, Kharid: Purchase
- Sale, SALE, Desp: Sale

Original variety and grade labels are retained. Ambiguous labels are not automatically classified as finger or bulb.

## Measure register

| BRD requirement | Measure | Output | SQL file | Status |
|---|---|---|---|---|
| R12 | Purchase price by month, variety and grade | R12_purchase_price.csv | R12_purchase_price.sql | Calculated; Erode market comparison pending |
| R13 | Sale price by buyer and product classification | R13_buyer_sale_price.csv | R13_buyer_sale_price.sql | Calculated for records with buyer codes |
| R14 | Days from sale to payment by buyer | R14_payment_delays.csv | R14_payment_delays.sql | Calculated for eligible records |
| R15 | Weekly Erode arrivals beside prices | erode_weekly.csv | R15_weekly_arrivals_prices.sql | Implemented; partial public data coverage |
| R16 | Month-end stock by product classification | R16_month_end_stock.csv | R16_month_end_stock.sql | Provisional; assumes zero opening stock |
| R17 | Gain from holding after holding cost | R17_holding_gain_status.csv | R17_holding_gain.sql | Blocked; benchmark prices and FIFO allocation unavailable |
| R18 | Old-crop stock separately | R18_old_crop_stock.csv | R18_old_crop_stock.sql | Provisional; explicit Old labels only |

## R12 — Purchase price

Weighted purchase rate per Qtl is calculated for each month, raw variety label and raw grade label:

SUM(quantity × rate per Qtl) / SUM(quantity)

The current result does not include the required comparison against the corresponding Erode modal market price. That comparison remains pending until the applicable benchmark data and product classification are validated.

## R13 — Buyer sale price

Weighted sale rate per Qtl is grouped by party code, raw variety and raw grade.

Only sale records with a party code, positive quantity and valid rate are included. Party codes are used instead of personal names.

## R14 — Payment delays

Payment delay is calculated as:

Payment date - transaction date

The current reconciliation found:
- Total sale records: 305
- Sale records with buyer code: 292
- Sale records with payment date: 284
- Negative payment delays: 15
- Zero or positive payment delays: 269
- Final eligible records after all calculation filters: 256
- Buyer groups in the output: 5

Negative delays are excluded from the measure and should remain visible as data-quality exceptions. Missing buyer codes and missing payment dates are also excluded.

## R15 — Weekly arrivals and prices

Agmarknet Daily Price Arrival Report data is used for Erode turmeric arrivals and modal prices.

Source file:

`data/raw/agmarknet/erode_turmeric_arrivals.csv`

Processed weekly output:

`data/analytics/market/erode_weekly.csv`

### Weekly aggregation conventions

- Reporting week: Monday to Sunday.
- Grouping: Market and Week Start.
- Weekly arrivals: Sum of reported daily arrival quantities in Metric Tonnes.
- Average modal price: Arithmetic mean of observed daily modal prices.
- Reported days: Number of distinct dates with observations in each market-week.

### Source data coverage

The dataset contains 314 daily records across four Erode markets:
- Chithode RM
- Erode RM
- Perundurai RM
- Thalavadi RM

Coverage limitations:
- Available date range: 25 March 2026 to 30 November 2026.
- No Erode records were available for 1 December 2025 to 24 March 2026 in the attempted Agmarknet report query.
- Within the available date range, 161 distinct dates have observations out of 251 calendar days.
- Weekly reporting frequency varies by market.
- Missing reporting dates are not treated as zero arrivals.
- Partial weeks and weeks with fewer reporting days are retained with their reported-day counts.

### SQL implementation and validation

The SQL query reads the processed weekly Erode dataset and returns 100 market-week records.

Every record is labelled with `PARTIAL` coverage status.

Validated weekly arrival totals:

| Market | Total arrivals (MT) |
|---|---:|
| Chithode RM | 1,306.84 |
| Erode RM | 14,333.36 |
| Perundurai RM | 7,009.08 |
| Thalavadi RM | 16.54 |
| **Total** | **22,665.82** |

Additional validation:
- Weekly records: 100
- Missing weekly modal prices: 0
- Non-positive weekly modal prices: 0
- All weekly arrival totals reconcile with the original Erode source data.

The original Agmarknet CSV is retained unchanged.

R15 is implemented and validated but remains partially covered. It must not be represented as a complete 12-month Erode market dataset.

## R16 — Month-end stock

Provisional closing stock is calculated cumulatively:

Opening stock + purchase quantity - sale quantity

The current calculation assumes zero opening stock and retains raw variety and grade labels.

It is not a confirmed physical stock balance until opening stock and product classification are validated.

## R17 — Gain from holding

The BRD specifies comparison against the Erode benchmark price in the purchase month, less holding and polishing costs.

The specified costs are:
- Holding cost: ₹90/Qtl/month
- Polishing cost: ₹150/Qtl once

This measure is blocked until benchmark prices and defensible purchase-to-sale FIFO allocations are available.

## R18 — Old-crop stock

The current provisional measure includes records explicitly labelled Old.

Other crop-year labels are not inferred or converted without business confirmation.

Closing quantity is calculated cumulatively from purchases and sales for the explicit Old classification.

## Known limitations and decisions pending

1. Erode public market data is available only from 25 March 2026 to 30 November 2026, with additional gaps in daily reporting. R15 is implemented with partial coverage. R12 and R17 benchmark comparisons require further validation of market-price applicability.
2. Business confirmation is required for ambiguous variety labels.
3. Crop-year mapping for New, 25-26 and 2026 remains unconfirmed.
4. R16 and R18 assume zero opening stock.
5. R17 requires FIFO allocation and benchmark prices.
6. Negative payment delays are excluded from R14 and must be reviewed.
7. Raw personal information must not be committed to the repository or shown in dashboards, reports, logs or screenshots.

## Reproducibility

Transaction measure outputs are generated by:

`build_week3_measures.py`

Transaction measure output files are stored in:

`reports/week3/`

Weekly market datasets are generated by:

`scripts/build_market_weekly.py`

Processed market datasets are stored in:

`data/analytics/market/`

All seven SQL files execute successfully in DuckDB.

R12, R13, R14, R16 and R18 SQL outputs were cross-checked against the Python-generated outputs; row keys and numeric measure values matched.

R15 reads the validated weekly Erode analytics dataset and returns 100 market-week records with explicit `PARTIAL` coverage status.

R17 remains blocked because defensible purchase-to-sale FIFO allocations and validated benchmark inputs are unavailable.

Date parsing preserves ISO YYYY-MM-DD dates and supports day-first formats.

Automated test suite:

`python -m pytest -q`

Latest test result: 30 passed, 0 failed.