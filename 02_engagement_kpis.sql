-- 02_engagement_kpis.sql
-- Core engagement metrics: Monthly Active Customers, orders per active
-- customer, and Average Order Value (AOV) trend.

SELECT
    strftime('%Y-%m', order_date) AS month,
    COUNT(DISTINCT customer_id)   AS active_customers,
    COUNT(order_id)               AS total_orders,
    ROUND(1.0 * COUNT(order_id) / COUNT(DISTINCT customer_id), 2) AS orders_per_active_customer,
    ROUND(SUM(revenue), 2)        AS monthly_revenue,
    ROUND(SUM(revenue) / COUNT(order_id), 2) AS avg_order_value
FROM transactions
GROUP BY month
ORDER BY month;
