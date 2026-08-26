-- 03_cohort_retention.sql
-- Builds a classic cohort retention matrix: for every acquisition-month
-- cohort, what % of customers were still active in month offset 0,1,2,3...

WITH first_purchase AS (
    SELECT customer_id, MIN(order_date) AS first_order_date
    FROM transactions
    GROUP BY customer_id
),
cohort_activity AS (
    SELECT
        t.customer_id,
        strftime('%Y-%m', fp.first_order_date) AS cohort_month,
        (
            (CAST(strftime('%Y', t.order_date) AS INT) - CAST(strftime('%Y', fp.first_order_date) AS INT)) * 12
            + (CAST(strftime('%m', t.order_date) AS INT) - CAST(strftime('%m', fp.first_order_date) AS INT))
        ) AS month_offset
    FROM transactions t
    JOIN first_purchase fp ON t.customer_id = fp.customer_id
),
cohort_size AS (
    SELECT cohort_month, COUNT(DISTINCT customer_id) AS cohort_customers
    FROM cohort_activity
    WHERE month_offset = 0
    GROUP BY cohort_month
)
SELECT
    ca.cohort_month,
    cs.cohort_customers,
    ca.month_offset,
    COUNT(DISTINCT ca.customer_id)                                AS active_customers,
    ROUND(100.0 * COUNT(DISTINCT ca.customer_id) / cs.cohort_customers, 1) AS retention_pct
FROM cohort_activity ca
JOIN cohort_size cs ON ca.cohort_month = cs.cohort_month
GROUP BY ca.cohort_month, ca.month_offset
ORDER BY ca.cohort_month, ca.month_offset;
