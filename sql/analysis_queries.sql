-- ============================================================
-- RETAIL E-COMMERCE: SQL ANALYSIS QUERIES
-- ============================================================
-- These queries analyze the cleaned master table.
-- Use with Power BI DirectQuery or export results.


-- ═══════════════════════════════════════════
-- KPI OVERVIEW
-- ═══════════════════════════════════════════
SELECT 
    SUM(price) AS total_revenue,
    SUM(freight_value) AS total_freight,
    SUM(price + freight_value) AS total_gmv,
    COUNT(DISTINCT order_id) AS total_orders,
    COUNT(DISTINCT customer_id) AS total_customers,
    COUNT(DISTINCT product_id) AS total_products,
    ROUND(AVG(price), 2) AS avg_item_price,
    ROUND(AVG(review_score), 2) AS avg_review_score
FROM master_table;


-- ═══════════════════════════════════════════
-- REVENUE BY MONTH (Trend)
-- ═══════════════════════════════════════════
SELECT 
    order_year,
    order_month,
    SUM(price) AS monthly_revenue,
    COUNT(DISTINCT order_id) AS monthly_orders,
    COUNT(DISTINCT customer_id) AS monthly_customers,
    ROUND(AVG(price), 2) AS avg_order_value
FROM master_table
GROUP BY order_year, order_month
ORDER BY order_year, order_month;


-- ═══════════════════════════════════════════
-- REVENUE BY STATE (Top 10)
-- ═══════════════════════════════════════════
SELECT 
    customer_state,
    customer_city,
    SUM(price) AS total_revenue,
    COUNT(DISTINCT order_id) AS total_orders,
    COUNT(DISTINCT customer_id) AS total_customers,
    ROUND(AVG(review_score), 2) AS avg_review
FROM master_table
GROUP BY customer_state, customer_city
ORDER BY total_revenue DESC
LIMIT 20;


-- ═══════════════════════════════════════════
-- PRODUCT CATEGORY PERFORMANCE
-- ═══════════════════════════════════════════
SELECT 
    product_category,
    SUM(price) AS total_revenue,
    COUNT(DISTINCT order_id) AS total_orders,
    ROUND(AVG(price), 2) AS avg_price,
    ROUND(AVG(review_score), 2) AS avg_review,
    SUM(CASE WHEN sentiment = 'Negative' THEN 1 ELSE 0 END) AS negative_reviews,
    ROUND(
        SUM(CASE WHEN sentiment = 'Negative' THEN 1.0 ELSE 0.0 END) / 
        NULLIF(COUNT(review_score), 0) * 100, 1
    ) AS negative_pct
FROM master_table
GROUP BY product_category
ORDER BY total_revenue DESC;


-- ═══════════════════════════════════════════
-- CUSTOMER SEGMENTATION
-- ═══════════════════════════════════════════
SELECT 
    CASE 
        WHEN order_count = 1 THEN '1-One-time'
        WHEN order_count BETWEEN 2 AND 3 THEN '2-Returning'
        WHEN order_count >= 4 THEN '3-Loyal'
    END AS customer_segment,
    COUNT(*) AS customer_count,
    ROUND(AVG(total_spent), 2) AS avg_lifetime_value,
    ROUND(AVG(avg_review), 2) AS avg_satisfaction
FROM (
    SELECT 
        customer_id,
        COUNT(DISTINCT order_id) AS order_count,
        SUM(price) AS total_spent,
        AVG(review_score) AS avg_review
    FROM master_table
    GROUP BY customer_id
) sub
GROUP BY customer_segment
ORDER BY customer_segment;


-- ═══════════════════════════════════════════
-- DELIVERY PERFORMANCE
-- ═══════════════════════════════════════════
SELECT 
    customer_state,
    ROUND(AVG(delivery_days), 1) AS avg_delivery_days,
    ROUND(AVG(is_late_delivery) * 100, 1) AS late_delivery_pct,
    COUNT(DISTINCT order_id) AS total_orders,
    ROUND(AVG(review_score), 2) AS avg_review
FROM master_table
WHERE delivery_days IS NOT NULL
GROUP BY customer_state
ORDER BY avg_delivery_days DESC;


-- ═══════════════════════════════════════════
-- DELIVERY TIME vs SATISFACTION
-- ═══════════════════════════════════════════
SELECT 
    CASE 
        WHEN delivery_days <= 7 THEN '1. 0-7 days'
        WHEN delivery_days <= 14 THEN '2. 8-14 days'
        WHEN delivery_days <= 21 THEN '3. 15-21 days'
        WHEN delivery_days <= 28 THEN '4. 22-28 days'
        ELSE '5. 28+ days'
    END AS delivery_bucket,
    COUNT(*) AS order_count,
    ROUND(AVG(review_score), 2) AS avg_review,
    ROUND(AVG(CASE WHEN review_score >= 4 THEN 1.0 ELSE 0.0 END) * 100, 1) AS satisfaction_pct
FROM master_table
WHERE delivery_days IS NOT NULL AND delivery_days > 0
GROUP BY delivery_bucket
ORDER BY delivery_bucket;


-- ═══════════════════════════════════════════
-- PAYMENT ANALYSIS
-- ═══════════════════════════════════════════
SELECT 
    payment_type,
    COUNT(*) AS transaction_count,
    SUM(payment_value) AS total_value,
    ROUND(AVG(payment_value), 2) AS avg_value,
    ROUND(AVG(payment_installments), 1) AS avg_installments
FROM master_table
WHERE payment_type IS NOT NULL
GROUP BY payment_type
ORDER BY total_value DESC;


-- ═══════════════════════════════════════════
-- YEAR-OVER-YEAR GROWTH
-- ═══════════════════════════════════════════
WITH yearly AS (
    SELECT 
        order_year,
        SUM(price) AS revenue,
        COUNT(DISTINCT order_id) AS orders,
        COUNT(DISTINCT customer_id) AS customers,
        ROUND(AVG(review_score), 2) AS avg_review
    FROM master_table
    GROUP BY order_year
)
SELECT 
    y1.order_year,
    y1.revenue,
    y1.orders,
    y1.customers,
    y1.avg_review,
    ROUND((y1.revenue - y2.revenue) / NULLIF(y2.revenue, 0) * 100, 1) AS revenue_growth_pct,
    ROUND((y1.orders - y2.orders) / NULLIF(y2.orders, 0) * 100, 1) AS orders_growth_pct
FROM yearly y1
LEFT JOIN yearly y2 ON y1.order_year = y2.order_year + 1
ORDER BY y1.order_year;


-- ═══════════════════════════════════════════
-- TOP SELLERS
-- ═══════════════════════════════════════════
SELECT 
    seller_id,
    COUNT(DISTINCT order_id) AS orders_fulfilled,
    SUM(price) AS total_revenue,
    ROUND(AVG(review_score), 2) AS avg_review,
    ROUND(AVG(delivery_days), 1) AS avg_delivery_days
FROM master_table
GROUP BY seller_id
ORDER BY total_revenue DESC
LIMIT 20;


-- ═══════════════════════════════════════════
-- WORST PERFORMING CATEGORIES (by review)
-- ═══════════════════════════════════════════
SELECT 
    product_category,
    ROUND(AVG(review_score), 2) AS avg_review,
    COUNT(DISTINCT order_id) AS total_orders,
    SUM(CASE WHEN review_score <= 2 THEN 1 ELSE 0 END) AS bad_reviews,
    ROUND(SUM(CASE WHEN review_score <= 2 THEN 1.0 ELSE 0.0 END) / 
          NULLIF(COUNT(review_score), 0) * 100, 1) AS bad_review_pct
FROM master_table
GROUP BY product_category
HAVING COUNT(DISTINCT order_id) >= 20
ORDER BY avg_review ASC
LIMIT 10;
