# Decision Log - HarvestIQ

## Decision 001: Transaction Type Classification

**Date:** 25 December 2026  
**Source:** Client clarification from Karthikeyan

Based on the client's understanding of the transaction records:

- PUR/Purchase and Kharid represent purchases from farmers.
- SALE and Desp represent sales by Bhavani Turmeric Traders to buyers.

**Qualification:** The client stated that this classification reflects his current understanding and has not yet been independently confirmed.

## Decision 002: Farmer and Buyer Anonymisation

**Farmer identifiers:**
- Farmer identifiers must be anonymised in clean datasets and other applicable outputs, in accordance with the BRD.
- The final farmer-code mapping must be consistent.

**Buyer identifiers:**
- Leave buyer identifiers unchanged for now, following the client's instruction.
- Buyer anonymisation is not specified in the current documents and remains undecided.

**Assumption:** Buyer identifiers will remain unchanged until the client provides a revised requirement.

**Status:** Client clarification received. Implementation pending identity-mapping checks.

## Decision 003: Farmer Identity Conflicts

**Date:** 25 December 2026

The client could not provide a resolution for conflicting farmer identities.

The following cases require data review:
- 101 farmer names associated with multiple party codes.
- 15 party codes associated with multiple farmer names.
- 80 farmer transaction rows with missing party codes.

**Status:** Pending data review. No automatic identity-matching rule approved.

## Decision 004: Submission Deliverables

**Date:** 25 December 2026  
**Deadline:** 12 January 2027

The client requested confirmation of readiness for the project report and demo video.

- Project report: Readiness not yet confirmed.
- Demo video: Readiness not yet confirmed.

**Status:** Pending verification. Neither deliverable is marked as met or missed at this stage.

## Decision 005: Implementation and Verification Status

**Date:** 25 December 2026

- Quantity standardisation to Quintals completed.
- Quantity conversion tests: 4 passed.
- Existing validation tests: 19 passed.
- Total automated tests: 23 passed.
- Privacy scan: no farmer-name or phone-number matches found in 74 scanned CSV files.
- Raw and clean CSV files are excluded from Git tracking.

**Outstanding items:**
- Farmer identity mapping requires data-review approval.
- Farmer anonymised codes have not yet been generated.
- Buyer identifiers remain unchanged according to client instruction.

**Status:** Partially completed. Farmer anonymisation is blocked pending identity-resolution guidance.

## Decision 006: Public Market Data — Agmarknet

**Date:** 2 January 2027
**Source:** Agmarknet Daily Price Arrival Report

### Markets and source files

- Erode, Tamil Nadu: `data/raw/agmarknet/erode_turmeric_arrivals.csv`
- Nizamabad, Telangana: `data/raw/agmarknet/nizamabad_turmeric_arrivals.csv`

### Source data validation

- Erode: 314 records, 22,665.82 metric tonnes.
- Nizamabad: 376 records, 90,511.00 metric tonnes.
- Both datasets contain Turmeric records.
- No missing arrival quantities or duplicate full rows were found.
- All arrival quantities use Metric Tonnes.

### Date coverage

- Erode: 25 March 2026 to 30 November 2026.
- Nizamabad: 1 December 2025 to 30 November 2026.
- Erode records from 1 December 2025 to 24 March 2026 were unavailable in the attempted Agmarknet report query.
- Erode has 161 distinct reporting dates across 251 calendar days in its available date range.

### Weekly aggregation implementation

Processing script:

`scripts/build_market_weekly.py`

Output files:

- `data/analytics/market/erode_weekly.csv`
- `data/analytics/market/nizamabad_weekly.csv`

Aggregation conventions:

- Reporting week: Monday to Sunday.
- Weekly arrivals: Sum of reported daily arrival quantities.
- Average modal price: Arithmetic mean of observed daily modal prices.
- Reported days: Number of distinct reporting dates per group.
- Erode grouping: Market and week.
- Nizamabad grouping: Market, variety and week.

### Weekly dataset validation

**Erode:**
- 100 market-week records.
- Total weekly arrivals: 22,665.82 MT.
- Chithode RM: 1,306.84 MT.
- Erode RM: 14,333.36 MT.
- Perundurai RM: 7,009.08 MT.
- Thalavadi RM: 16.54 MT.

**Nizamabad:**
- 106 market-variety-week records.
- Total weekly arrivals: 90,511.00 MT.
- Bulb: 35,948.20 MT.
- Finger: 54,562.80 MT.

Weekly arrival totals reconcile with the respective original source files.

### R15 SQL implementation

SQL file:

`sql/week3/R15_weekly_arrivals_prices.sql`

R15 reads the processed Erode weekly dataset and returns 100 market-week records.

Each result is labelled `PARTIAL` to make incomplete source coverage explicit.

Validation results:
- Total arrivals: 22,665.82 MT.
- Missing weekly modal prices: 0.
- Non-positive weekly modal prices: 0.
- All four Erode markets retained.

R15 is implemented and validated for available data but does not provide complete 12-month Erode coverage.

### Data handling

- Original downloaded CSV files are retained unchanged.
- `data/raw/` is excluded from Git tracking.
- Processed weekly datasets are stored separately under `data/analytics/market/`.

**Status:** Partially completed. Weekly aggregation and R15 SQL implementation are complete for available data. Nizamabad covers the requested period. Erode historical coverage remains incomplete, and missing reporting dates must not be interpreted as zero arrivals.