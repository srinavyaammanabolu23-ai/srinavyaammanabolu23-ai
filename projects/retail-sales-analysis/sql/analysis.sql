-- Retail sales and profit analysis | SQLite
-- Open data/retail_sales.sqlite, then run each section.
-- All data is fictional; results are a worked practice example.

-- 1. Quality checks: expected 240 rows, 0 duplicates, 0 unmatched products, 0 invalid data.
SELECT COUNT(*) AS order_rows, COUNT(*) - COUNT(DISTINCT order_id) AS duplicate_ids,
       SUM(CASE WHEN p.product_id IS NULL THEN 1 ELSE 0 END) AS unmatched_products,
       SUM(CASE WHEN o.quantity IS NULL OR o.quantity<=0 OR o.discount_pct IS NULL OR o.discount_pct NOT BETWEEN 0 AND 100
                     OR o.order_date IS NULL OR o.region IS NULL OR o.channel IS NULL THEN 1 ELSE 0 END) AS invalid_rows
FROM orders AS o LEFT JOIN products AS p ON o.product_id=p.product_id;

-- 2. Define a reusable view: a join plus derived metrics, no raw rows changed.
DROP VIEW IF EXISTS temp.retail_metrics;
CREATE TEMP VIEW retail_metrics AS
SELECT o.order_id,o.order_date,o.region,o.channel,o.product_id,p.product_name,p.category,
       o.quantity,o.discount_pct,p.unit_price_inr,p.unit_cost_inr,
       ROUND(o.quantity*p.unit_price_inr,2) AS gross_sales,
       ROUND(o.quantity*p.unit_price_inr*(1-o.discount_pct/100.0),2) AS net_sales,
       ROUND(o.quantity*(p.unit_price_inr*(1-o.discount_pct/100.0)-p.unit_cost_inr),2) AS profit
FROM orders o JOIN products p ON o.product_id=p.product_id;

-- 3. Overall KPI reconciliation
SELECT COUNT(*) AS orders, ROUND(SUM(net_sales),2) AS net_sales_inr,
       ROUND(SUM(profit),2) AS profit_inr,
       ROUND(100.0*SUM(profit)/NULLIF(SUM(net_sales),0),2) AS margin_pct
FROM retail_metrics;

-- 4. Monthly performance
SELECT STRFTIME('%Y-%m',order_date) AS month, COUNT(*) AS orders,
       ROUND(SUM(net_sales),2) AS net_sales_inr, ROUND(SUM(profit),2) AS profit_inr,
       ROUND(100.0*SUM(profit)/NULLIF(SUM(net_sales),0),2) AS margin_pct
FROM retail_metrics GROUP BY month ORDER BY month;

-- 5. Region performance
SELECT region, COUNT(*) AS orders, ROUND(SUM(net_sales),2) AS net_sales_inr,
       ROUND(SUM(profit),2) AS profit_inr,
       ROUND(100.0*SUM(profit)/NULLIF(SUM(net_sales),0),2) AS margin_pct
FROM retail_metrics GROUP BY region ORDER BY net_sales_inr DESC;

-- 6. Product category performance
SELECT category, COUNT(*) AS orders, ROUND(SUM(net_sales),2) AS net_sales_inr,
       ROUND(SUM(profit),2) AS profit_inr,
       ROUND(100.0*SUM(profit)/NULLIF(SUM(net_sales),0),2) AS margin_pct
FROM retail_metrics GROUP BY category ORDER BY net_sales_inr DESC;

-- 7. Top five products by sales, not by margin
SELECT product_name, COUNT(*) AS orders, ROUND(SUM(net_sales),2) AS net_sales_inr,
       ROUND(SUM(profit),2) AS profit_inr,
       ROUND(100.0*SUM(profit)/NULLIF(SUM(net_sales),0),2) AS margin_pct
FROM retail_metrics GROUP BY product_name ORDER BY net_sales_inr DESC LIMIT 5;

-- 8. Channel performance
SELECT channel, COUNT(*) AS orders, ROUND(SUM(net_sales),2) AS net_sales_inr,
       ROUND(SUM(profit),2) AS profit_inr,
       ROUND(100.0*SUM(profit)/NULLIF(SUM(net_sales),0),2) AS margin_pct,
       ROUND(AVG(discount_pct),2) AS avg_discount_pct
FROM retail_metrics GROUP BY channel ORDER BY net_sales_inr DESC;

-- 9. Discount and profitability
SELECT discount_pct, COUNT(*) AS orders, ROUND(SUM(net_sales),2) AS net_sales_inr,
       ROUND(SUM(profit),2) AS profit_inr,
       ROUND(100.0*SUM(profit)/NULLIF(SUM(net_sales),0),2) AS margin_pct
FROM retail_metrics GROUP BY discount_pct ORDER BY discount_pct;
