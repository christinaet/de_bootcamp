-- stg_customers.sql
-- Staging model: clean and type-cast raw loyalty customers
-- Source: raw_loyalty_customers (loaded in Day 1 Session 3)

SELECT
    customer_id,
    full_name,
    email,
    phone,
    date_of_birth,
    CAST(zip_code AS VARCHAR) AS zip_code,
    signup_date,
    loyalty_tier,
    loaded_at,
    source_file
FROM {{ source('raw', 'raw_loyalty_customers') }}
WHERE customer_id IS NOT NULL
