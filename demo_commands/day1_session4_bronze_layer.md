# The Bronze Layer: CSV vs Parquet - Day 1, Session 4

## Prerequisites
- Session 3 demo completed (course_demo.duckdb exists with customer tables)
- `seeds/transactions.csv` present

## Commands (in order)

### Step 1: Run the bronze layer script
```bash
python scripts/02_bronze_layer.py
```
This picks up from session 3. It loads transactions, shows the naming convention, and compares CSV and Parquet side by side. Watch for three things: file size, schema preservation, and query speed.

### Step 2: Explore the format comparison (optional, if time permits)
```bash
duckdb course_demo.duckdb
```
Then inside DuckDB:
```sql
COPY raw_transactions TO 'output/transactions.csv' (HEADER, DELIMITER ',');
COPY raw_transactions TO 'output/transactions.parquet' (FORMAT PARQUET);

DESCRIBE SELECT * FROM read_csv_auto('output/transactions.csv');
DESCRIBE SELECT * FROM read_parquet('output/transactions.parquet');

SELECT store_name, COUNT(*) AS txn_count, ROUND(SUM(total_amount), 2) AS revenue
FROM read_parquet('output/transactions.parquet')
WHERE total_amount IS NOT NULL
GROUP BY store_name
ORDER BY revenue DESC;
```
Compare the `DESCRIBE` output. With this small, clean dataset DuckDB infers CSV types correctly, so both schemas match. With messier or larger data, CSV re-reads often produce wrong types (e.g. zip codes as integers, timestamps as strings). Parquet preserves types exactly because they're embedded in the file format. You can also query Parquet files directly without loading them into a table.

### Step 3: Verify types survive the round-trip
```sql
SELECT transaction_date, typeof(transaction_date) FROM read_csv_auto('output/transactions.csv') LIMIT 3;

SELECT transaction_date, typeof(transaction_date) FROM read_parquet('output/transactions.parquet') LIMIT 3;
```
For this dataset both return DATE. But CSV type inference is fragile: add a row with `"TBD"` in a date column and the whole column becomes VARCHAR. Parquet types are fixed at write time. That's why production bronze layers use Parquet.

## Expected Output
The script prints: current tables, naming convention breakdown, file size comparison (Parquet ~50-70% smaller), schema comparison (CSV types inferred vs Parquet types preserved), query performance benchmark, data quality flags, and full schema for all three tables plus Parquet files on disk.

## Takeaway
CSV gets you started. Parquet is where you land. The bronze layer in a production lakehouse is Parquet files in object storage: type-safe, compressed, queryable, and versioned. The naming convention (raw_* for untouched, staging_* for governed) keeps the layer organized as it grows.
