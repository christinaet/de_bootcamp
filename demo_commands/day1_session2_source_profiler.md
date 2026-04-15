# The Source Profiler - Day 1, Session 2

## Prerequisites
- DuckDB Python package installed (`pip install duckdb`)
- Repo cloned and `cd` into the root directory
- `seeds/loyalty_customers.csv` and `seeds/supply_chain.csv` present

## Commands (in order)

### Step 1: Look at the raw files
```bash
head -5 seeds/loyalty_customers.csv
head -5 seeds/supply_chain.csv
```
You should see two files: `loyalty_customers.csv` (customer data from a loyalty app) and `supply_chain.csv` (supply chain orders). Next we'll profile both with DuckDB without any manual inspection.

### Step 2: Run the profiler
```bash
python scripts/00_source_profiler.py
```
This script loads each CSV and runs the same profiling queries against it: schema detection, null analysis, cardinality, PII scanning, and a compact summary. Compare the output for the clean source vs. the messy one.

### Step 3: Interactive exploration (optional, if time permits)
```bash
duckdb
```
Then inside DuckDB:
```sql
SELECT * FROM read_csv_auto('seeds/supply_chain.csv') LIMIT 5;

SELECT order_date, typeof(order_date) FROM read_csv_auto('seeds/supply_chain.csv');

SELECT order_id, quantity FROM read_csv_auto('seeds/supply_chain.csv')
WHERE TRY_CAST(quantity AS INTEGER) IS NULL AND quantity IS NOT NULL;

SELECT DISTINCT supplier_name FROM read_csv_auto('seeds/supply_chain.csv')
ORDER BY supplier_name;
```
With the profile in hand, use these queries to dig into specific problems: mixed date formats, text in numeric columns, inconsistent naming. These are the things your ingestion pipeline needs to handle.

## Expected Output
The script prints two full profiles side by side, then a comparison summary. The clean CSV shows consistent types and detected PII (email, phone patterns). The messy CSV shows mixed types, high null rates, non-numeric values in numeric columns, and inconsistent supplier names.

## Takeaway
Source discovery is a script, not a meeting. Ten lines of SQL, two minutes of work, and you know what you're dealing with. Run this on every new data source before writing any pipeline code.
