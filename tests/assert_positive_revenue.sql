-- assert_positive_revenue.sql
-- Circuit breaker: revenue should never be negative

SELECT
    store_id,
    store_name,
    sale_date,
    revenue
FROM {{ ref('fct_daily_sales') }}
WHERE revenue < 0
