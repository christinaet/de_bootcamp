# Ethical Loading with DuckDB - Day 1, Session 3

## Prerequisites
- DuckDB Python package installed (`pip install duckdb`)
- Repo cloned and `cd` into the root directory
- `seeds/loyalty_customers.csv` present

## Commands (in order)

### Step 1: Show the raw CSV
```bash
head -5 seeds/loyalty_customers.csv
```
This is the loyalty customer data: 15 rows. Note the PII columns: full names, emails, phone numbers, dates of birth. This data needs governance from the moment it enters the system.

### Step 2: Run the ethical loading script
```bash
python scripts/01_ethical_loading.py
```
The script does four things: loads the raw CSV into DuckDB unchanged, creates a staging table with PII hashed, shows you the before and after, and stamps everything with ingestion metadata.

### Step 3: Inspect interactively (optional)
```bash
duckdb course_demo.duckdb
```
Then inside DuckDB:
```sql
SELECT * FROM raw_loyalty_customers LIMIT 3;

SELECT * FROM staging_loyalty_customers LIMIT 3;

SELECT r.full_name, s.full_name_hash
FROM raw_loyalty_customers r
JOIN staging_loyalty_customers s ON r.customer_id = s.customer_id
LIMIT 3;
```
The raw table has actual names and emails. The staging table has MD5 hashes. An analyst working with the staging table can join, filter, and aggregate without ever seeing the actual PII.

## Expected Output
The script prints four sections: raw data with PII visible, staging data with PII hashed, a side-by-side comparison, and the ingestion metadata (loaded_at, source_file).

## Takeaway
The raw layer is complete and untouched. The staging layer applies governance (PII masking) on top. If the masking logic changes, you re-derive from raw. You never lose data.
