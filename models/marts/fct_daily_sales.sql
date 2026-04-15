-- fct_daily_sales.sql
-- Fact: daily sales aggregated by store

SELECT
    t.store_id,
    t.store_name,
    t.transaction_date AS sale_date,
    COUNT(t.transaction_id) AS transaction_count,
    SUM(t.item_count) AS total_items,
    ROUND(SUM(t.total_amount), 2) AS revenue,
    ROUND(AVG(t.total_amount), 2) AS avg_transaction_value,
    COUNT(DISTINCT t.customer_id) AS unique_customers
FROM {{ ref('stg_transactions') }} t
GROUP BY t.store_id, t.store_name, t.transaction_date
