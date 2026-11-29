-- ============================================================
-- ЭТАП 2. Сбор и выгрузка данных (SQL)
-- Демонстрация: SELECT, JOIN, GROUP BY, HAVING, агрегаты (SUM, MAX, MIN, AVG), оконные функции
-- ============================================================

-- Q1. Выручка и прибыль по регионам (SELECT, JOIN, GROUP BY, SUM, AVG)
SELECT 
    o.region,
    COUNT(DISTINCT o.order_id) AS orders_count,
    SUM(o.sales) AS total_sales,
    SUM(o.profit) AS total_profit,
    AVG(o.sales) AS avg_check,
    ROUND((SUM(o.profit) / SUM(o.sales)) * 100, 2) AS margin_pct
FROM orders o
JOIN stores s ON o.store_id = s.store_id
GROUP BY o.region
ORDER BY total_sales DESC;

-- Q2. Топ-10 клиентов по LTV (SELECT, JOIN, GROUP BY, SUM, оконная функция RANK)
WITH customer_ltv AS (
    SELECT 
        o.customer_id,
        c.customer_name, 
        SUM(o.sales) AS ltv,
        COUNT(o.order_id) AS orders_count
    FROM orders o
    JOIN customers c ON o.customer_id = c.customer_id
    GROUP BY o.customer_id, c.customer_name
)
SELECT 
    customer_id,
    customer_name,
    ltv,
    orders_count,
    RANK() OVER (ORDER BY ltv DESC) AS rnk
FROM customer_ltv
ORDER BY rnk
LIMIT 10;

-- Q3. Влияние скидок на маржинальность (SELECT, JOIN, CASE, GROUP BY, AVG, HAVING)
SELECT 
    p.category,
    CASE 
        WHEN o.discount = 0 THEN '0% (Без скидки)'
        WHEN o.discount <= 0.1 THEN '1-10%'
        WHEN o.discount <= 0.2 THEN '11-20%'
        ELSE '>20%'
    END AS discount_group,
    COUNT(*) AS orders_count,
    AVG(o.profit / o.sales) * 100 AS avg_margin_pct
FROM orders o
JOIN products p ON o.product_id = p.product_id
GROUP BY p.category, discount_group
HAVING AVG(o.profit / o.sales) > 0 -- HAVING: отсекаем убыточные группы
ORDER BY avg_margin_pct DESC;

-- Q4. Топ-10 магазинов по прибыли (CTE, JOIN, GROUP BY, SUM, AVG, оконная функция RANK)
WITH store_profit AS (
    SELECT 
        s.store_name,
        s.region,
        SUM(o.profit) AS total_profit,
        AVG(o.profit) AS avg_profit_per_order
    FROM orders o
    JOIN stores s ON o.store_id = s.store_id
    GROUP BY s.store_name, s.region
)
SELECT 
    store_name,
    region,
    total_profit,
    avg_profit_per_order,
    RANK() OVER (ORDER BY total_profit DESC) AS rnk
FROM store_profit
ORDER BY rnk
LIMIT 10;