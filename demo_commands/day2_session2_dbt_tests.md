# dbt Tests as Circuit Breakers - Day 2, Session 2

## Prerequisites
- Session 1 demo completed (dbt models built)

## Commands (in order)

### Step 1: Show test definitions
```bash
cat models/staging/schema.yml
```
Tests are defined in YAML alongside the models. Unique, not_null, accepted_values, relationships: four test types that cover 80% of quality issues.

### Step 2: Run tests (should pass)
```bash
dbt test --profiles-dir .
```
All green. The data is clean. Now we break it.

### Step 3: Introduce a bad row
```bash
duckdb course_demo.duckdb -c "
INSERT INTO raw_transactions VALUES
('T001', 'C999', 'S01', 'Downtown Main', '2024-01-15', '08:32:00',
 2, 9.50, 'credit', CURRENT_TIMESTAMP, 'manual_insert', 'bad_batch');
"
```
This inserts a duplicate transaction_id (T001 already exists) and a customer_id (C999) that has no match in the customer table.

### Step 4: Run tests again (should fail)
```bash
dbt test --profiles-dir .
```
Two failures: the unique test on transaction_id, and the relationships test on customer_id. In production, this would block downstream models. That's the circuit breaker.

### Step 5: Show custom test
```bash
cat tests/assert_positive_revenue.sql
```
Custom tests are SQL queries that return rows when something is wrong. This one catches negative revenue, a business logic error rather than a schema error.

### Step 6: Source freshness check
```bash
cat models/staging/sources.yml
dbt source freshness --profiles-dir .
```
dbt has built-in source freshness checks. You define thresholds in your sources YAML ("warn after 24 hours, error after 48"). dbt checks the loaded_at timestamp and reports how stale each source is.

### Step 7: Clean up the bad row
```bash
duckdb course_demo.duckdb -c "
DELETE FROM raw_transactions WHERE source_file = 'manual_insert';
"
```

## Takeaway
Tests are not optional. Every test is a bug you catch before a stakeholder does. Start with unique, not_null, and relationships on every table.
