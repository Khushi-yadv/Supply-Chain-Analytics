-- ============================================================
-- Dataset: DataCo Smart Supply Chain (180,519 orders, 2015-2017)
-- ============================================================

-- 1. LATE DELIVERY RISK BY REGION (identify worst-performing geographies)
-- Business question: Where should the supply chain team focus improvement efforts first?
SELECT
    order_region,
    COUNT(*) AS total_orders,
    SUM(late_delivery_risk) AS late_orders,
    ROUND(100.0 * SUM(late_delivery_risk) / COUNT(*), 2) AS late_pct,
    ROUND(AVG(shipping_delay_days), 2) AS avg_delay_days
FROM supply_chain_clean
GROUP BY order_region
ORDER BY late_pct DESC;


-- 2. LATE DELIVERY RISK BY SHIPPING MODE
-- Business question: Is a specific shipping mode systematically underperforming?
SELECT
    shipping_mode,
    COUNT(*) AS total_orders,
    ROUND(100.0 * SUM(late_delivery_risk) / COUNT(*), 2) AS late_pct,
    ROUND(AVG(days_for_shipping_real), 2) AS avg_actual_days,
    ROUND(AVG(days_for_shipment_scheduled), 2) AS avg_scheduled_days
FROM supply_chain_clean
GROUP BY shipping_mode
ORDER BY late_pct DESC;


-- 3. YoY DEMAND TREND BY PRODUCT CATEGORY (top 10 categories by volume)
-- Business question: Which categories are growing/shrinking, for demand planning input
WITH yearly_sales AS (
    SELECT category_name, order_year, SUM(order_item_quantity) AS units_sold
    FROM supply_chain_clean
    GROUP BY category_name, order_year
)
SELECT
    category_name,
    MAX(CASE WHEN order_year = 2016 THEN units_sold END) AS units_2016,
    MAX(CASE WHEN order_year = 2017 THEN units_sold END) AS units_2017,
    ROUND(100.0 * (MAX(CASE WHEN order_year = 2017 THEN units_sold END)
        - MAX(CASE WHEN order_year = 2016 THEN units_sold END))
        / NULLIF(MAX(CASE WHEN order_year = 2016 THEN units_sold END), 0), 2) AS yoy_growth_pct
FROM yearly_sales
GROUP BY category_name
ORDER BY units_2017 DESC
LIMIT 10;


-- 4. ABC ANALYSIS ON PRODUCTS (Pareto: which products drive 80% of profit)
-- Business question: classic supply-chain prioritization technique
WITH product_profit AS (
    SELECT product_name, SUM(order_profit_per_order) AS total_profit
    FROM supply_chain_clean
    GROUP BY product_name
),
ranked AS (
    SELECT *,
        SUM(total_profit) OVER (ORDER BY total_profit DESC) AS running_total,
        SUM(total_profit) OVER () AS grand_total
    FROM product_profit
)
SELECT
    product_name,
    total_profit,
    ROUND(100.0 * running_total / grand_total, 2) AS cumulative_pct,
    CASE
        WHEN running_total / grand_total <= 0.8 THEN 'A'
        WHEN running_total / grand_total <= 0.95 THEN 'B'
        ELSE 'C'
    END AS abc_class
FROM ranked
ORDER BY total_profit DESC;


-- 5. LEAD TIME VARIABILITY BY MARKET (planning risk indicator)
-- Business question: which markets have unpredictable shipping = harder to plan safety stock for
SELECT
    market,
    ROUND(AVG(days_for_shipping_real), 2) AS avg_shipping_days,
    ROUND(STDDEV(days_for_shipping_real), 2) AS shipping_days_stddev,
    COUNT(*) AS total_orders
FROM supply_chain_clean
GROUP BY market
ORDER BY shipping_days_stddev DESC;


-- 6. MONTHLY DEMAND TREND (input for forecasting model)
SELECT
    order_yearmonth,
    SUM(order_item_quantity) AS total_units,
    SUM(sales) AS total_sales,
    COUNT(DISTINCT order_id) AS total_orders
FROM supply_chain_clean
GROUP BY order_yearmonth
ORDER BY order_yearmonth;


-- 7. HIGH-RISK SEGMENT: customer_segment x order_region late delivery hotspots
-- Business question: where should process-improvement rollout be prioritized first
SELECT
    customer_segment,
    order_region,
    COUNT(*) AS total_orders,
    ROUND(100.0 * SUM(late_delivery_risk) / COUNT(*), 2) AS late_pct
FROM supply_chain_clean
GROUP BY customer_segment, order_region
HAVING COUNT(*) > 200
ORDER BY late_pct DESC
LIMIT 15;
SELECT COUNT(*) FROM supply_chain_clean;