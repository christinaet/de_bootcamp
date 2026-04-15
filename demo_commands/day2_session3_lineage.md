# Lineage Demo - Day 2, Session 3

## Prerequisites
- dbt project with models and tests from Sessions 1-2

## Commands (in order)

### Step 1: Generate docs
```bash
dbt docs generate --profiles-dir .
```
dbt auto-generates documentation and a dependency graph from your project. Every model, every test, every relationship.

### Step 2: Serve docs (if network allows)
```bash
dbt docs serve --profiles-dir . --port 8080
```
This opens a documentation site with a DAG view. Open it in a browser and trace the lineage.

### Step 3: List all models in the project
```bash
dbt ls --profiles-dir . --resource-type model --output path
```
This prints every model in dependency order. You should see four:
```
models/staging/stg_customers.sql
models/staging/stg_transactions.sql
models/marts/dim_customers.sql
models/marts/fct_daily_sales.sql
```

### Step 4: Trace upstream (what does fct_daily_sales depend on?)
```bash
dbt ls --profiles-dir . --select +fct_daily_sales --resource-type model --output path
```
The `+` prefix shows everything upstream. You should see stg_transactions and fct_daily_sales. If raw_transactions breaks, these are the models affected.

### Step 5: Trace downstream (what breaks if stg_customers changes?)
```bash
dbt ls --profiles-dir . --select stg_customers+ --resource-type model --output path
```
The `+` suffix shows everything downstream. You should see stg_customers and dim_customers. If the loyalty app changes its schema, both of these need attention.

### Step 6: Impact analysis - combine both directions
```bash
dbt ls --profiles-dir . --select +fct_daily_sales+ --resource-type model --output path
```
`+model+` shows both upstream and downstream of a model. This is the full blast radius for any change touching fct_daily_sales.

## Takeaway
When something breaks at 2 AM, lineage is the difference between a 5-minute fix and a 3-hour investigation. dbt gives it to you for free via `ref()`.
