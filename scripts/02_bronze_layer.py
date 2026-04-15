"""
Day 1, Session 4 Demo: The Bronze Layer
=========================================
This script builds on the Session 3 demo. It loads a second data source
(transactions), demonstrates the raw_/staging_ naming convention, and
compares CSV vs Parquet formats to show why format matters in the bronze layer.

Run from the repo root (after running 01_ethical_loading.py):
    python scripts/02_bronze_layer.py
"""

import duckdb
import os
import time

DB_PATH = "course_demo.duckdb"
SEED_PATH = "seeds/transactions.csv"
OUTPUT_DIR = "output"

os.makedirs(OUTPUT_DIR, exist_ok=True)
conn = duckdb.connect(DB_PATH)

# ─── Step 1: Show current state ───
print("=" * 65)
print("STEP 1: Current database state (from Session 3)")
print("=" * 65)

tables = conn.execute("SHOW TABLES").fetchdf()
print("Tables in database:")
print(tables.to_string(index=False))
print()

# ─── Step 2: Load second data source (transactions) ───
print("=" * 65)
print("STEP 2: Loading raw transactions (naming: raw_{source}_{entity})")
print("=" * 65)

conn.execute("DROP TABLE IF EXISTS raw_transactions")
conn.execute(f"""
    CREATE TABLE raw_transactions AS
    SELECT
        *,
        CURRENT_TIMESTAMP AS loaded_at,
        '{SEED_PATH}' AS source_file,
        'batch_20240124_001' AS batch_id
    FROM read_csv_auto('{SEED_PATH}')
""")

row_count = conn.execute("SELECT COUNT(*) FROM raw_transactions").fetchone()[0]
print(f"Loaded {row_count} rows into raw_transactions")
print()

# Show naming convention
print("Naming convention in our bronze layer:")
tables = conn.execute("SHOW TABLES").fetchdf()
for t in tables["name"]:
    prefix = "RAW (untouched source)" if t.startswith("raw_") else "STAGING (governed)"
    print(f"  {t:35s} -> {prefix}")
print()

# ─── Step 3: CSV vs Parquet comparison ───
print("=" * 65)
print("STEP 3: CSV vs Parquet: why format matters")
print("=" * 65)
print()

# Export to both formats
conn.execute(f"COPY raw_transactions TO '{OUTPUT_DIR}/transactions.csv' (HEADER, DELIMITER ',')")
conn.execute(f"COPY raw_transactions TO '{OUTPUT_DIR}/transactions.parquet' (FORMAT PARQUET)")

csv_size = os.path.getsize(f"{OUTPUT_DIR}/transactions.csv")
parquet_size = os.path.getsize(f"{OUTPUT_DIR}/transactions.parquet")
compression = round((1 - parquet_size / csv_size) * 100, 1)

print(f"File size comparison:")
print(f"  CSV:     {csv_size:,} bytes")
print(f"  Parquet: {parquet_size:,} bytes")
print(f"  Parquet is {compression}% smaller")
print()

# Schema preservation comparison
csv_schema = conn.execute(f"""
    DESCRIBE SELECT * FROM read_csv_auto('{OUTPUT_DIR}/transactions.csv')
""").fetchdf()
parquet_schema = conn.execute(f"""
    DESCRIBE SELECT * FROM read_parquet('{OUTPUT_DIR}/transactions.parquet')
""").fetchdf()

merged = csv_schema[["column_name", "column_type"]].rename(columns={"column_type": "csv_type"})
merged["parquet_type"] = parquet_schema["column_type"]
merged["match"] = merged.apply(lambda r: "ok" if r["csv_type"] == r["parquet_type"] else "DIFFERS", axis=1)

print("Schema comparison (CSV re-read vs Parquet re-read):")
print("-" * 60)
print(merged.to_string(index=False))
print()

diffs = merged[merged["match"] == "DIFFERS"]
if len(diffs) > 0:
    print(f"{len(diffs)} column(s) lost type info in the CSV round-trip.")
else:
    print("DuckDB inferred all CSV types correctly for this small dataset.")
    print("With larger or messier data, CSV round-trips often lose types.")
print()

# ─── Step 4: Query performance comparison ───
print("=" * 65)
print("STEP 4: Query performance: CSV vs Parquet")
print("=" * 65)
print()

query = "SELECT store_name, COUNT(*) AS txn_count, ROUND(SUM(total_amount), 2) AS revenue FROM {} WHERE total_amount IS NOT NULL GROUP BY store_name ORDER BY revenue DESC"

# CSV query
start = time.perf_counter()
for _ in range(100):
    conn.execute(query.format(f"read_csv_auto('{OUTPUT_DIR}/transactions.csv')")).fetchall()
csv_time = (time.perf_counter() - start) * 10  # ms per query (avg of 100)

# Parquet query
start = time.perf_counter()
for _ in range(100):
    conn.execute(query.format(f"read_parquet('{OUTPUT_DIR}/transactions.parquet')")).fetchall()
parquet_time = (time.perf_counter() - start) * 10

print(f"Query: revenue by store (avg of 100 runs)")
print(f"  CSV:     {csv_time:.2f} ms")
print(f"  Parquet: {parquet_time:.2f} ms")
if csv_time > parquet_time:
    print(f"  Parquet is {csv_time/parquet_time:.1f}x faster")
print()

# Show the actual query result
print("Result (from Parquet):")
result = conn.execute(query.format(f"read_parquet('{OUTPUT_DIR}/transactions.parquet')")).fetchdf()
print(result.to_string(index=False))
print()

# ─── Step 5: Data quality flag ───
print("=" * 65)
print("STEP 5: Data quality check from the bronze layer")
print("=" * 65)
print()

nulls = conn.execute("""
    SELECT transaction_id, customer_id, store_name, total_amount
    FROM raw_transactions
    WHERE total_amount IS NULL
""").fetchdf()
print("Transactions with NULL amounts (data quality flag):")
print(nulls.to_string(index=False))
print("(We can see and address these issues because the raw layer is queryable.)")
print()

# ─── Step 6: Schema overview ───
print("=" * 65)
print("STEP 6: Bronze layer, complete schema overview")
print("=" * 65)

for table in ["raw_loyalty_customers", "staging_loyalty_customers", "raw_transactions"]:
    print(f"\n{table}:")
    print("-" * 45)
    cols = conn.execute(f"DESCRIBE {table}").fetchdf()
    print(cols[["column_name", "column_type"]].to_string(index=False))

print()
print(f"\nParquet files on disk (this is your bronze layer in a real lakehouse):")
for f in sorted(os.listdir(OUTPUT_DIR)):
    size = os.path.getsize(f"{OUTPUT_DIR}/{f}")
    print(f"  {OUTPUT_DIR}/{f:30s}  {size:,} bytes")

print()
print("=" * 65)
print("DAY 1 COMPLETE")
print("=" * 65)
print()
print("Bronze layer summary:")
print("  raw_loyalty_customers       - Source data, untouched, with metadata")
print("  staging_loyalty_customers   - PII hashed, ready for downstream use")
print("  raw_transactions            - Transaction data, untouched, with metadata")
print("  output/transactions.parquet - Bronze layer in Parquet (type-safe, compressed)")
print()
print("CSV got us started. Parquet is where we land.")
print("Everything downstream (transformations, business logic, serving)")
print("builds on this foundation. If anything breaks, we go back to raw.")

conn.close()
