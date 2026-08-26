-- 01_acquisition_kpis.sql
-- Measures new-customer acquisition trend by month (the customer's first
-- transaction month is treated as their acquisition / cohort month).

WITH first_purchase AS (
    SELECT
        customer_id,
        MIN(order_date) AS first_order_date
    FROM transactions
    GROUP BY customer_id
)
SELECT
    strftime('%Y-%m', first_order_date) AS acquisition_month,
    COUNT(DISTINCT customer_id)         AS new_customers
FROM first_purchase
GROUP BY acquisition_month
ORDER BY acquisition_month;
