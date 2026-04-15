# Data Modeling with dbt core - Day 2, Session 1

## Prerequisites
- Day 1 demos completed (course_demo.duckdb has raw tables)
- dbt-core and dbt-duckdb installed (`pip install dbt-core dbt-duckdb`)
- Run from repo root

## Commands (in order)

### Step 1: Show project structure
```bash
find models/ -name "*.sql" | sort
```
Four SQL files. Two staging models that clean raw data, two marts models that build the star schema. This is the full transformation layer.

### Step 2: Inspect a staging model
```bash
cat models/staging/stg_customers.sql
```
Staging models are thin wrappers. This one casts zip_code to string, filters nulls, and selects the columns needed. No business logic here, just cleaning.

### Step 3: Inspect the fact table
```bash
cat models/marts/fct_daily_sales.sql
```
This is the gold layer. It aggregates transactions by store and date, calculates revenue, and counts unique customers. The `ref()` function is how dbt knows this model depends on stg_transactions.

### Step 4: Run dbt
```bash
dbt run --profiles-dir .
```
dbt runs the models in dependency order: staging first, then marts. Four models, all green.

### Step 5: Query the star schema
```bash
duckdb course_demo.duckdb -c "
SELECT store_name, sale_date, revenue, unique_customers
FROM fct_daily_sales
ORDER BY revenue DESC
LIMIT 10;
"
```
You now have a queryable star schema built from the raw CSVs. Bronze to silver to gold.

## Takeaway
dbt is a thin layer over SQL that gives you dependency management, testing, and documentation. The modeling patterns (stg_, dim_, fct_) work at any scale.
