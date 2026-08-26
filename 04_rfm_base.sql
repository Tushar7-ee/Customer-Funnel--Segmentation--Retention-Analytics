-- 04_rfm_base.sql
-- Produces the raw Recency / Frequency / Monetary inputs per customer.
-- Recency = days since last order, measured against the dataset's max date
-- (i.e. "as of today" for this analysis).

WITH ref AS (
    SELECT MAX(order_date) AS max_date FROM transactions
)
SELECT
    t.customer_id,
    CAST(julianday((SELECT max_date FROM ref)) - julianday(MAX(t.order_date)) AS INT) AS recency_days,
    COUNT(DISTINCT t.order_id)     AS frequency,
    ROUND(SUM(t.revenue), 2)       AS monetary
FROM transactions t
GROUP BY t.customer_id
ORDER BY monetary DESC;
