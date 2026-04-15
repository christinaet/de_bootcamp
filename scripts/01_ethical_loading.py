"""
Day 1, Session 3 Demo: Ethical Loading using DuckDB
=====================================================
This script demonstrates loading raw data into DuckDB while applying
basic governance: preserving the raw layer, hashing PII, and adding metadata.

Run from the repo root:
    python scripts/01_ethical_loading.py
"""

import duckdb
from datetime import datetime

DB_PATH = "course_demo.duckdb"
SEED_PATH = "seeds/loyalty_customers.csv"

conn = duckdb.connect(DB_PATH)

# ─── Step 1: Load raw data completely unchanged ───
print("=" * 60)
print("STEP 1: Loading raw loyalty customers (unchanged)")
print("=" * 60)

conn.execute("DROP TABLE IF EXISTS raw_loyalty_customers")
conn.execute(f"""
    CREATE TABLE raw_loyalty_customers AS
    SELECT
        *,
        CURRENT_TIMESTAMP AS loaded_at,
        '{SEED_PATH}' AS source_file
    FROM read_csv_auto('{SEED_PATH}')
""")

row_count = conn.execute("SELECT COUNT(*) FROM raw_loyalty_customers").fetchone()[0]
print(f"Loaded {row_count} rows into raw_loyalty_customers")
print()

# Show the raw data (with PII visible)
print("Raw data sample (PII visible, this is the raw layer):")
print("-" * 60)
result = conn.execute("""
    SELECT customer_id, full_name, email, phone, zip_code, loaded_at
    FROM raw_loyalty_customers
    LIMIT 5
""").fetchdf()
print(result.to_string(index=False))
print()

# ─── Step 2: Create staging table with PII hashed ───
print("=" * 60)
print("STEP 2: Creating staging table with PII hashed")
print("=" * 60)

conn.execute("DROP TABLE IF EXISTS staging_loyalty_customers")
conn.execute("""
    CREATE TABLE staging_loyalty_customers AS
    SELECT
        customer_id,
        md5(full_name) AS full_name_hash,
        md5(COALESCE(email, '')) AS email_hash,
        md5(COALESCE(phone, '')) AS phone_hash,
        md5(COALESCE(CAST(date_of_birth AS VARCHAR), '')) AS dob_hash,
        zip_code,
        signup_date,
        md5(COALESCE(device_id, '')) AS device_id_hash,
        loyalty_tier,
        loaded_at,
        source_file
    FROM raw_loyalty_customers
""")

print("Staging data sample (PII is hashed):")
print("-" * 60)
result = conn.execute("""
    SELECT customer_id, full_name_hash, email_hash, zip_code, loyalty_tier
    FROM staging_loyalty_customers
    LIMIT 5
""").fetchdf()
print(result.to_string(index=False))
print()

# ─── Step 3: Side-by-side comparison ───
print("=" * 60)
print("STEP 3: Side-by-side comparison: raw vs staging")
print("=" * 60)

result = conn.execute("""
    SELECT
        r.customer_id,
        r.full_name AS raw_name,
        s.full_name_hash AS staged_name,
        r.email AS raw_email,
        s.email_hash AS staged_email
    FROM raw_loyalty_customers r
    JOIN staging_loyalty_customers s ON r.customer_id = s.customer_id
    LIMIT 5
""").fetchdf()
print(result.to_string(index=False))
print()

# ─── Step 4: Show metadata ───
print("=" * 60)
print("STEP 4: Ingestion metadata")
print("=" * 60)

result = conn.execute("""
    SELECT customer_id, loaded_at, source_file
    FROM raw_loyalty_customers
    LIMIT 3
""").fetchdf()
print(result.to_string(index=False))
print()

print("Demo complete. Database saved to:", DB_PATH)
print()
print("The raw layer is untouched. If the hashing logic was wrong,")
print("you can always re-derive staging from raw.")

conn.close()
