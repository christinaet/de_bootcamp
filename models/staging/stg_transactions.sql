-- stg_transactions.sql
-- Staging model: clean and type-cast raw transactions
-- Source: raw_transactions (loaded in Day 1 Session 4)

SELECT
    transaction_id,
    customer_id,
    store_id,
    store_name,
    transaction_date,
    transaction_time,
    item_count,
    total_amount,
    payment_method,
    loaded_at,
    source_file
FROM {{ source('raw', 'raw_transactions') }}
WHERE transaction_id IS NOT NULL
  AND total_amount IS NOT NULL
