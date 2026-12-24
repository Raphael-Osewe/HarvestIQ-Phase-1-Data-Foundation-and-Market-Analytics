# HarvestIQ – Data Validation and Quality Control

## 1. Project Overview

HarvestIQ is a data-quality and analytics solution for turmeric trading data.

This module implements automated validation checks, duplicate detection, test-row identification, CURCUMIN review, and row-level accounting for monthly transaction data.

## 2. Dataset Overview

- Input directory: `data/raw/`
- Number of monthly source files: 12
- Reporting period: December 2025 to November 2026
- Total source records: 2,476
- Columns per file: 18

The monthly files are processed individually by `run_monthly_pipeline.py`.

## 3. Validation Implementation

Written validation rules are maintained in `validation/validation_rules.py`.

The pipeline checks all 18 columns:

| Column | Validation rule |
|---|---|
| TXN_NO | Must not be empty |
| TXN_DATE | Must contain a valid date |
| TYPE | Must not be empty |
| PARTY_CODE | Optional; must not be blank if provided |
| PARTY_NAME | Must not be empty |
| MOBILE | Optional; must contain exactly 10 digits |
| VILLAGE | Optional; must not be blank if provided |
| VARIETY | Must not be empty |
| GRADE | Must not be empty |
| QTY | Must be a positive number |
| UNIT | Must not be empty |
| RATE | Must be a positive number |
| AMOUNT | Must be a positive number |
| MARKET | Optional; must not be blank if provided |
| PAY_DATE | Optional; must contain a valid date |
| REMARKS | Optional; must not be blank if provided |
| CROP_YEAR | Optional; must follow an accepted observed format |
| CURCUMIN | Must contain a numeric percentage. If blank, a numeric percentage explicitly identified in REMARKS is accepted. |

Validation failures are reported at column and row level.

## 4. Pipeline Execution

The multi-month workflow is executed through:

```powershell
python run_monthly_pipeline.py
```

The pipeline performs:

1. Monthly source-file discovery.
2. Column validation.
3. Duplicate detection.
4. Row-level accounting.
5. CURCUMIN review.
6. Test-row candidate scanning.
7. Monthly and annual summary generation.

The pipeline returns a failure status when validation errors are present. Report-generation stages continue so that issues can be reviewed.

## 5. Generated Reports

Reports are stored in the `reports/` directory.

### Annual report

| Report | Description |
|---|---|
| annual_summary.csv | Consolidated results across all processed monthly files |

### Monthly reports

Each month has its own folder under `reports/monthly/`.

| Report | Description |
|---|---|
| validation_report.csv | Validation result for every column |
| duplicate_rows.csv | Exact duplicate groups and repeated transaction-ID candidates |
| row_accounting.csv | Row-level status and reason |
| curcumin_review.csv | Invalid or unresolved CURCUMIN values requiring review |
| test_rows.csv | Rows containing potential test-data markers |

## 6. Multi-Month Validation Results

The latest pipeline execution produced the following results:

- Monthly files processed: 12
- Total source records: 2,476
- Total columns checked across files: 216
- Total loaded records: 1,518
- Total set-aside records: 49
- Total records requiring review: 909
- Total unique validation-failed rows: 891
- Total duplicate-related rows listed: 145
- Test-row candidates identified: 0
- CURCUMIN review values: 891

All 2,476 source rows are accounted for:

| Status | Records |
|---|---:|
| LOADED | 1,518 |
| SET_ASIDE | 49 |
| REVIEW_REQUIRED | 909 |
| **Total** | **2,476** |

The pipeline completed processing all 12 files but reported validation errors because unresolved CURCUMIN values remain. The generated reports preserve these records for review.

## 7. Findings and Pending Clarifications

### CURCUMIN

The analysis identified:

- 1,354 records with numeric values in CURCUMIN.
- 357 records with qualitative values such as high, medium, or low.
- 231 blank CURCUMIN records with numeric values explicitly identified in REMARKS.
- 268 blank records with other remarks.
- 266 blank records without remarks.

The numeric remarks fallback is applied only when CURCUMIN is blank and REMARKS explicitly identifies a numeric CURCUMIN value.

A total of 891 records remain flagged for review. Qualitative values and unrelated numbers in REMARKS are not automatically accepted.

The original source data is not modified.

### CROP_YEAR

Observed representations include:

- New
- Old
- 2026
- 25-26
- 2025-26

The validation checks accepted observed formats but does not assign business meaning to New or Old.

### Duplicate transaction IDs

Across the monthly files:

- 99 rows belong to exact duplicate groups.
- 44 rows have repeated transaction IDs with differing contents.
- 145 duplicate-related rows are listed in the reports.

The row-accounting report separately identifies records set aside and records requiring review.

No original source records are deleted.

### Test-row scan

No automatic test-marker candidates were identified in the processed files.

Manual review is still necessary because keyword-based scanning cannot guarantee that every test record is identified.

### Mobile numbers

The implemented check validates non-empty mobile values as exactly 10 digits.

Confirmation of the business rule is recommended.

## 8. Limitations and Open Business Rules

- Qualitative CURCUMIN values require business confirmation.
- Blank CURCUMIN values without a valid numeric percentage in REMARKS require review.
- Repeated transaction IDs with different contents require investigation.
- Crop-year business mapping requires confirmation.
- Test-row detection is keyword-based and requires manual review.
- Global uniqueness of TXN_NO across different monthly files has not been confirmed.
- Duplicate detection is currently performed within each monthly file only. Cross-month transaction matching is pending business confirmation.
- The current pipeline processes the available monthly files from December 2025 to November 2026; it does not yet establish a complete calendar-year 2026 dataset.

## 9. Data Privacy

Farmer names and mobile numbers should not be exposed in dashboards, reports, screenshots, logs, or public repositories.

Raw transaction files should not be committed to version control or shared publicly.

The `.gitignore` configuration excludes private raw CSV files and generated reports from Git tracking.

## 10. Conclusion

The HarvestIQ multi-month validation module processes 12 monthly transaction files containing 2,476 source records.

It implements automated column checks, duplicate detection, test-row candidate scanning, CURCUMIN review, row-level accounting, and annual summary generation.

All source rows are accounted for, and the generated reports distinguish loaded records, set-aside records, and records requiring review.

The dataset is not yet fully accepted because 891 records remain flagged for validation review, primarily due to unresolved CURCUMIN values. Other business-rule questions, including duplicate transaction IDs and crop-year interpretation, also require confirmation.