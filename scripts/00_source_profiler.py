"""
Day 1, Session 2 Demo: The Source Profiler
=============================================
This script shows how to profile an unfamiliar CSV using DuckDB
in under two minutes, building a source profile programmatically.

Run from the repo root:
    python scripts/00_source_profiler.py
"""

import duckdb

conn = duckdb.connect(":memory:")

def profile_csv(filepath, label):
    """Profile a CSV file and print a source discovery report."""
    print("=" * 65)
    print(f"SOURCE PROFILE: {label}")
    print(f"File: {filepath}")
    print("=" * 65)
    print()

    # Load the file
    conn.execute(f"CREATE OR REPLACE TABLE profiling AS SELECT * FROM read_csv_auto('{filepath}')")

    # Basic stats
    row_count = conn.execute("SELECT COUNT(*) FROM profiling").fetchone()[0]
    col_count = conn.execute("SELECT COUNT(*) FROM information_schema.columns WHERE table_name = 'profiling'").fetchone()[0]
    print(f"Rows: {row_count}  |  Columns: {col_count}")
    print()

    # Schema with inferred types
    print("SCHEMA (auto-inferred):")
    print("-" * 45)
    schema = conn.execute("DESCRIBE profiling").fetchdf()
    print(schema[["column_name", "column_type"]].to_string(index=False))
    print()

    # Null analysis
    print("NULL ANALYSIS:")
    print("-" * 45)
    columns = conn.execute(
        "SELECT column_name FROM information_schema.columns WHERE table_name = 'profiling'"
    ).fetchall()

    for (col,) in columns:
        result = conn.execute(f"""
            SELECT
                COUNT(*) - COUNT("{col}") AS null_count,
                ROUND(100.0 * (COUNT(*) - COUNT("{col}")) / COUNT(*), 1) AS null_pct,
                COUNT(DISTINCT "{col}") AS distinct_count
            FROM profiling
        """).fetchone()
        null_count, null_pct, distinct = result
        flag = " ** HAS NULLS" if null_count > 0 else ""
        print(f"  {col:25s}  nulls: {null_count:3d} ({null_pct:5.1f}%)  distinct: {distinct:4d}{flag}")
    print()

    # PII detection (simple pattern matching)
    print("PII SCAN:")
    print("-" * 45)
    pii_found = False
    for (col,) in columns:
        try:
            email_count = conn.execute(f"""
                SELECT COUNT(*) FROM profiling
                WHERE CAST("{col}" AS VARCHAR) LIKE '%@%.%'
            """).fetchone()[0]
            if email_count > 0:
                print(f"  {col:25s}  ** LIKELY EMAIL ({email_count} matches)")
                pii_found = True
        except Exception:
            pass

        try:
            phone_count = conn.execute(f"""
                SELECT COUNT(*) FROM profiling
                WHERE regexp_matches(CAST("{col}" AS VARCHAR), '^\\d{{3}}-\\d{{4}}$')
            """).fetchone()[0]
            if phone_count > 0:
                print(f"  {col:25s}  ** LIKELY PHONE ({phone_count} matches)")
                pii_found = True
        except Exception:
            pass

    if not pii_found:
        print("  No obvious PII patterns detected.")
    print()

    # Sample values
    print("SAMPLE VALUES (first 3 rows):")
    print("-" * 45)
    sample = conn.execute("SELECT * FROM profiling LIMIT 3").fetchdf()
    print(sample.to_string(index=False))
    print()

    # Compact summary table
    print("COMPACT SOURCE PROFILE:")
    print("-" * 65)
    print(f"  {'Column':25s} {'Type':12s} {'Null%':>7s} {'Distinct':>8s}")
    print(f"  {'-'*25} {'-'*12} {'-'*7} {'-'*8}")
    for (col,) in columns:
        result = conn.execute(f"""
            SELECT
                ANY_VALUE(typeof("{col}")) AS col_type,
                ROUND(100.0 * (COUNT(*) - COUNT("{col}")) / COUNT(*), 1) AS null_pct,
                COUNT(DISTINCT "{col}") AS distinct_count
            FROM profiling
        """).fetchone()
        col_type, null_pct, distinct = result
        print(f"  {col:25s} {col_type:12s} {null_pct:6.1f}% {distinct:8d}")
    print()


# ─── Profile the clean CSV ───
print()
print("*" * 65)
print("  STEP 1: Profile a clean data source")
print("*" * 65)
print()
profile_csv("seeds/loyalty_customers.csv", "Loyalty Customers (Clean)")


# ─── Profile the messy CSV ───
print()
print("*" * 65)
print("  STEP 2: Profile a messy data source")
print("*" * 65)
print()
profile_csv("seeds/supply_chain.csv", "Supply Chain Orders (Messy)")


# ─── Comparison summary ───
print("=" * 65)
print("COMPARISON: Clean vs. Messy")
print("=" * 65)
print()
print("Loyalty Customers:")
print("  - Consistent types, low null rate, PII detected (email, phone)")
print("  - Primary key (customer_id) looks solid: 15 distinct in 15 rows")
print("  - Ready for ingestion with PII masking")
print()
print("Supply Chain Orders:")
print("  - Mixed date formats (ISO, US slash, text)")
print("  - 'quantity' column has non-numeric values ('BULK')")
print("  - 'unit_cost' column has text value ('twelve')")
print("  - Missing supplier IDs on some rows")
print("  - Supplier name inconsistencies ('Dairy Fresh LLC' vs 'dairy fresh')")
print("  - Needs significant cleaning before it's trustworthy")
print()
print("This is your source profile. Save it, share it with your team,")
print("and reference it when you build your pipeline.")

conn.close()
