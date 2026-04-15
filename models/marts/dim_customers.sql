-- dim_customers.sql
-- Dimension: customer profiles for star schema

SELECT
    customer_id,
    full_name,
    loyalty_tier,
    signup_date,
    zip_code
FROM {{ ref('stg_customers') }}
