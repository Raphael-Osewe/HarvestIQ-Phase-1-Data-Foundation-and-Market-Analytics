# HarvestIQ – Phase 1: Data Foundation & Market Analytics

Initial repository setup and Python environment for the HarvestIQ Phase 1 data foundation and market analytics project.

## Requirements

- **Python** 3.11 or higher
- **Git** (for version control)

## Setup Instructions

1. **Clone the repository**
   ```bash
   git clone <your-repository-url>
   cd HarvestIQ-Phase-1-Data-Foundation-and-Market-Analytics
   Create and activate a virtual environment

Windows (PowerShell):

python -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1


macOS / Linux:

python3 -m venv .venv
source .venv/bin/activate


Install dependencies

pip install -r requirements.txt
Verify installation

python --version
python -c "import duckdb, polars, pandas, pandera; print('Everything works!')"


Data Ingestion & Reconciliation

The dataset consists of 12 monthly transaction CSV files (BTT_book_2025_12.csv through BTT_book_2026_11.csv). Raw data files and the generated DuckDB database are excluded from Git.

Place all 12 untouched CSV files inside data/raw/.

Run the ingestion script:

python load_raw.py


The script will:

Compute a SHA-256 checksum for each file before and after loading to confirm zero modifications on disk.

Count the data rows (excluding the header) in each file.

Load all 12 files as received (all_varchar=true) into the raw_transactions table in data/harvestiq.duckdb.

Reconcile loaded + set-aside rows against expected file row counts (difference = 0).

Output the full audit trail to data/load_log.csv.
What Not to Commit

data/raw/*.csv (raw transaction files)

data/*.duckdb (local database files)
   
