-- =====================================================================
-- SmartCart | E-commerce Order & Return Management System
-- SQL analysis file (validated on SQLite 3; notes for MySQL/SQL Server inline)
-- Data: synthetic 30-day extract, 1 Nov - 30 Nov 2026 (extract date 7 Dec 2026)
-- =====================================================================

-- ---------- PART A: SCHEMA (DDL) ----------
-- Primary keys, foreign keys and 1:N relationships are what Part 11.2 of the plan asks you to explain.
CREATE TABLE customers   (customer_id INTEGER PRIMARY KEY, customer_name TEXT, city TEXT, state TEXT, city_tier INTEGER, registered_on DATE, is_guest INTEGER);
CREATE TABLE products    (product_id INTEGER PRIMARY KEY, sku TEXT UNIQUE, product_name TEXT, category TEXT, selling_price REAL, cost_price REAL);
CREATE TABLE warehouses  (warehouse_id INTEGER PRIMARY KEY, warehouse_name TEXT, city TEXT, region TEXT);
CREATE TABLE couriers    (courier_id INTEGER PRIMARY KEY, courier_name TEXT);
CREATE TABLE orders      (order_id INTEGER PRIMARY KEY, customer_id INTEGER REFERENCES customers, order_date DATETIME, order_amount REAL,
                          payment_mode TEXT, order_status TEXT, cancel_reason TEXT, cancel_at DATETIME,
                          warehouse_id INTEGER REFERENCES warehouses, courier_id INTEGER REFERENCES couriers);
CREATE TABLE order_details(order_detail_id INTEGER PRIMARY KEY, order_id INTEGER REFERENCES orders, product_id INTEGER REFERENCES products,
                          quantity INTEGER, unit_price REAL, line_amount REAL);
CREATE TABLE payments    (payment_id INTEGER PRIMARY KEY, order_id INTEGER REFERENCES orders, amount REAL, payment_mode TEXT, payment_status TEXT);
CREATE TABLE inventory   (product_id INTEGER PRIMARY KEY REFERENCES products, available_stock INTEGER, reserved_stock INTEGER, reorder_level INTEGER, last_updated DATETIME);
CREATE TABLE stock_audit (audit_id INTEGER PRIMARY KEY, product_id INTEGER REFERENCES products, audit_date DATE, system_stock INTEGER, physical_stock INTEGER);
CREATE TABLE shipments   (shipment_id INTEGER PRIMARY KEY, order_id INTEGER REFERENCES orders, courier_id INTEGER, warehouse_id INTEGER,
                          dispatch_due DATETIME, dispatched_at DATETIME, delivered_at DATETIME, rto_at DATETIME, shipment_status TEXT, rto_reason TEXT, dispatch_delay_h REAL);
CREATE TABLE returns     (return_id INTEGER PRIMARY KEY, order_detail_id INTEGER REFERENCES order_details, order_id INTEGER REFERENCES orders,
                          requested_at DATETIME, return_reason TEXT, return_status TEXT, pickup_at DATETIME, return_qty INTEGER);
CREATE TABLE refunds     (refund_id INTEGER PRIMARY KEY, order_id INTEGER REFERENCES orders, return_id INTEGER REFERENCES returns, refund_type TEXT,
                          refund_amount REAL, refund_status TEXT, initiated_at DATETIME, paid_at DATETIME, refund_ref TEXT UNIQUE);

-- ---------- PART B: BUSINESS QUESTIONS (Part 14.2 of the plan) ----------
-- @Q01 Total orders
SELECT COUNT(*) AS total_orders FROM orders;

-- @Q02 Total revenue (gross order value, all statuses) and net delivered revenue
SELECT ROUND(SUM(order_amount),0) AS gross_order_value,
       ROUND(SUM(CASE WHEN order_status='Delivered' THEN order_amount END),0) AS delivered_value,
       ROUND(AVG(order_amount),0) AS avg_order_value
FROM orders;

-- @Q03 Top 10 selling products by units (cancelled orders excluded)
SELECT p.sku, p.product_name, p.category, SUM(od.quantity) AS units_sold, ROUND(SUM(od.line_amount),0) AS revenue
FROM order_details od JOIN orders o ON o.order_id=od.order_id JOIN products p ON p.product_id=od.product_id
WHERE o.order_status<>'Cancelled'
GROUP BY p.product_id ORDER BY units_sold DESC LIMIT 10;

-- @Q04 Daily sales trend (use strftime('%Y-%m', order_date) for monthly; MySQL: DATE_FORMAT, SQL Server: FORMAT)
SELECT DATE(order_date) AS order_day, COUNT(*) AS orders, ROUND(SUM(order_amount),0) AS order_value
FROM orders GROUP BY DATE(order_date) ORDER BY order_day;

-- @Q05 Weekly revenue by category
SELECT strftime('%W', o.order_date) AS week_no, p.category, ROUND(SUM(od.line_amount),0) AS revenue
FROM order_details od JOIN orders o ON o.order_id=od.order_id JOIN products p ON p.product_id=od.product_id
WHERE o.order_status<>'Cancelled' GROUP BY week_no, p.category ORDER BY week_no, p.category;

-- @Q06 Cancelled orders by reason
SELECT cancel_reason, COUNT(*) AS cancelled_orders, ROUND(100.0*COUNT(*)/(SELECT COUNT(*) FROM orders WHERE order_status='Cancelled'),1) AS pct_of_cancellations
FROM orders WHERE order_status='Cancelled' GROUP BY cancel_reason ORDER BY cancelled_orders DESC;

-- @Q07 Customers with multiple orders (registered customers only)
SELECT c.customer_id, c.customer_name, c.city, COUNT(*) AS orders, ROUND(SUM(o.order_amount),0) AS lifetime_value
FROM orders o JOIN customers c ON c.customer_id=o.customer_id WHERE c.is_guest=0
GROUP BY c.customer_id HAVING COUNT(*)>=3 ORDER BY orders DESC, lifetime_value DESC LIMIT 15;

-- @Q08 Repeat-customer share
SELECT SUM(CASE WHEN n>1 THEN 1 ELSE 0 END) AS repeat_customers, COUNT(*) AS customers_with_orders,
       ROUND(100.0*SUM(CASE WHEN n>1 THEN 1 ELSE 0 END)/COUNT(*),1) AS repeat_pct
FROM (SELECT customer_id, COUNT(*) n FROM orders o JOIN customers c USING(customer_id) WHERE c.is_guest=0 GROUP BY customer_id);

-- @Q09 Low-stock and out-of-stock products
SELECT p.sku, p.product_name, p.category, i.available_stock, i.reserved_stock, i.reorder_level,
       CASE WHEN i.available_stock=0 THEN 'Out of stock' ELSE 'Low stock' END AS stock_flag
FROM inventory i JOIN products p ON p.product_id=i.product_id
WHERE i.available_stock<=i.reorder_level ORDER BY i.available_stock, i.reorder_level DESC LIMIT 20;

-- @Q10 Stock-health summary
SELECT SUM(available_stock=0) AS out_of_stock_skus,
       SUM(available_stock>0 AND available_stock<=reorder_level) AS low_stock_skus,
       SUM(available_stock>reorder_level) AS healthy_skus, COUNT(*) AS total_skus FROM inventory;

-- @Q11 Products with highest return rate (min 150 units sold)
WITH sold AS (SELECT od.product_id, SUM(od.quantity) AS units FROM order_details od JOIN orders o USING(order_id) WHERE o.order_status='Delivered' GROUP BY od.product_id),
     ret  AS (SELECT od.product_id, SUM(r.return_qty) AS ret_units FROM returns r JOIN order_details od USING(order_detail_id) WHERE r.return_status<>'Rejected' GROUP BY od.product_id)
SELECT p.sku, p.product_name, p.category, s.units, COALESCE(r.ret_units,0) AS returned_units, ROUND(100.0*COALESCE(r.ret_units,0)/s.units,1) AS return_rate_pct
FROM sold s JOIN products p USING(product_id) LEFT JOIN ret r USING(product_id)
WHERE s.units>=150 ORDER BY return_rate_pct DESC LIMIT 10;

-- ---------- PART C: KPI QUERIES (Part 13 formulas) ----------
-- @K01 Cancellation rate = Cancelled / Total orders
SELECT ROUND(100.0*SUM(order_status='Cancelled')/COUNT(*),2) AS cancellation_rate_pct FROM orders;
-- @K02 RTO rate = RTO / Dispatched ; Delivery success = Delivered / Dispatched
SELECT COUNT(dispatched_at) AS dispatched, SUM(shipment_status='RTO') AS rto, SUM(shipment_status='Delivered') AS delivered,
       ROUND(100.0*SUM(shipment_status='RTO')/COUNT(dispatched_at),2) AS rto_rate_pct,
       ROUND(100.0*SUM(shipment_status='Delivered')/COUNT(dispatched_at),2) AS delivery_success_pct FROM shipments;
-- @K03 Return rate = Orders with an accepted return / Delivered orders
SELECT COUNT(DISTINCT r.order_id) AS returned_orders, (SELECT COUNT(*) FROM orders WHERE order_status='Delivered') AS delivered_orders,
       ROUND(100.0*COUNT(DISTINCT r.order_id)/(SELECT COUNT(*) FROM orders WHERE order_status='Delivered'),2) AS return_rate_pct
FROM returns r WHERE r.return_status<>'Rejected';
-- @K04 On-time dispatch = dispatched by due time / orders due for dispatch (non-cancelled, due before extract date)
SELECT COUNT(*) AS orders_due, SUM(dispatched_at IS NOT NULL AND dispatched_at<=dispatch_due) AS on_time,
       ROUND(100.0*SUM(dispatched_at IS NOT NULL AND dispatched_at<=dispatch_due)/COUNT(*),2) AS on_time_dispatch_pct FROM shipments;
-- @K05 Inventory accuracy = SKUs where system count = physical count / SKUs audited
SELECT COUNT(*) AS skus_audited, SUM(system_stock=physical_stock) AS matched,
       ROUND(100.0*SUM(system_stock=physical_stock)/COUNT(*),2) AS inventory_accuracy_pct FROM stock_audit;
-- @K06 Average refund processing time (days, paid refunds) by type
SELECT refund_type, COUNT(*) AS paid_refunds, ROUND(AVG(julianday(paid_at)-julianday(initiated_at)),1) AS avg_days
FROM refunds WHERE refund_status='Paid' GROUP BY refund_type
UNION ALL SELECT 'ALL', COUNT(*), ROUND(AVG(julianday(paid_at)-julianday(initiated_at)),1) FROM refunds WHERE refund_status='Paid';
-- @K07 Pending refunds (count and value)
SELECT refund_status, COUNT(*) AS refunds, ROUND(SUM(refund_amount),0) AS value FROM refunds WHERE refund_status<>'Paid' GROUP BY refund_status;

-- ---------- PART D: ROOT-CAUSE QUERIES (BA validation of Part 6.3 hypotheses) ----------
-- @R01 RTO rate by payment mode (COD vs prepaid)
SELECT CASE WHEN o.payment_mode='COD' THEN 'COD' ELSE 'Prepaid' END AS payment_type, COUNT(s.dispatched_at) AS dispatched,
       SUM(s.shipment_status='RTO') AS rto, ROUND(100.0*SUM(s.shipment_status='RTO')/COUNT(s.dispatched_at),1) AS rto_rate_pct
FROM shipments s JOIN orders o USING(order_id) GROUP BY payment_type;
-- @R02 RTO rate by city tier
SELECT c.city_tier, COUNT(s.dispatched_at) AS dispatched, ROUND(100.0*SUM(s.shipment_status='RTO')/COUNT(s.dispatched_at),1) AS rto_rate_pct
FROM shipments s JOIN orders o USING(order_id) JOIN customers c USING(customer_id) GROUP BY c.city_tier ORDER BY c.city_tier;
-- @R03 RTO rate and on-time dispatch by courier
SELECT cr.courier_name, COUNT(s.dispatched_at) AS dispatched, ROUND(100.0*SUM(s.shipment_status='RTO')/COUNT(s.dispatched_at),1) AS rto_rate_pct
FROM shipments s JOIN couriers cr USING(courier_id) GROUP BY cr.courier_name ORDER BY rto_rate_pct DESC;
-- @R04 On-time dispatch by warehouse
SELECT w.warehouse_name, COUNT(*) AS orders_due, ROUND(100.0*SUM(s.dispatched_at IS NOT NULL AND s.dispatched_at<=s.dispatch_due)/COUNT(*),1) AS on_time_pct,
       ROUND(AVG(s.dispatch_delay_h),1) AS avg_delay_hours
FROM shipments s JOIN warehouses w USING(warehouse_id) GROUP BY w.warehouse_name ORDER BY on_time_pct;
-- @R05 Cancellation rate: orders with late dispatch vs on-time (is delay linked to cancellation?)
SELECT d.festive_window, COUNT(*) AS orders, ROUND(100.0*SUM(o.order_status='Cancelled')/COUNT(*),2) AS cancel_rate_pct
FROM orders o JOIN (SELECT order_id, CASE WHEN DATE(order_date) BETWEEN '2026-11-04' AND '2026-11-08' THEN 'Pre-Diwali (4-8 Nov)' ELSE 'Other days' END AS festive_window FROM orders) d USING(order_id)
GROUP BY d.festive_window;
-- @R06 Return reasons by category
SELECT p.category, r.return_reason, COUNT(*) AS returns
FROM returns r JOIN order_details od USING(order_detail_id) JOIN products p USING(product_id) WHERE r.return_status<>'Rejected'
GROUP BY p.category, r.return_reason ORDER BY p.category, returns DESC;
-- @R07 Return rate by category (units)
SELECT p.category, SUM(od.quantity) AS delivered_units,
       ROUND(100.0*SUM(CASE WHEN r.return_id IS NOT NULL AND r.return_status<>'Rejected' THEN r.return_qty ELSE 0 END)/SUM(od.quantity),1) AS return_rate_pct
FROM order_details od JOIN orders o USING(order_id) JOIN products p USING(product_id) LEFT JOIN returns r USING(order_detail_id)
WHERE o.order_status='Delivered' GROUP BY p.category ORDER BY return_rate_pct DESC;
-- @R08 Profitability by category (delivered orders, net of returns not netted - gross margin view)
SELECT p.category, ROUND(SUM(od.line_amount),0) AS revenue, ROUND(SUM(od.quantity*p.cost_price),0) AS cogs,
       ROUND(100.0*(SUM(od.line_amount)-SUM(od.quantity*p.cost_price))/SUM(od.line_amount),1) AS gross_margin_pct
FROM order_details od JOIN orders o USING(order_id) JOIN products p USING(product_id) WHERE o.order_status='Delivered' GROUP BY p.category ORDER BY revenue DESC;
-- @R09 Top 10 products by gross profit
SELECT p.sku, p.product_name, ROUND(SUM(od.line_amount-od.quantity*p.cost_price),0) AS gross_profit
FROM order_details od JOIN orders o USING(order_id) JOIN products p USING(product_id) WHERE o.order_status='Delivered' GROUP BY p.product_id ORDER BY gross_profit DESC LIMIT 10;

-- ---------- PART E: WINDOW-FUNCTION EXAMPLES (interview favourites) ----------
-- @W01 Rank products inside each category by revenue
SELECT * FROM (SELECT p.category, p.product_name, ROUND(SUM(od.line_amount),0) AS revenue,
       RANK() OVER (PARTITION BY p.category ORDER BY SUM(od.line_amount) DESC) AS rnk
FROM order_details od JOIN orders o USING(order_id) JOIN products p USING(product_id) WHERE o.order_status<>'Cancelled' GROUP BY p.product_id) WHERE rnk<=3 ORDER BY category, rnk;
-- @W02 7-day moving average of daily orders
SELECT order_day, orders, ROUND(AVG(orders) OVER (ORDER BY order_day ROWS BETWEEN 6 PRECEDING AND CURRENT ROW),0) AS orders_7d_avg
FROM (SELECT DATE(order_date) order_day, COUNT(*) orders FROM orders GROUP BY DATE(order_date));

-- ---------- PART F: DATA-QUALITY / UAT CHECKS ----------
-- @D01 Orphan check: order lines whose order does not exist (expect 0)
SELECT COUNT(*) AS orphan_lines FROM order_details od LEFT JOIN orders o USING(order_id) WHERE o.order_id IS NULL;
-- @D02 Order amount must equal sum of its lines (expect 0 mismatches)
SELECT COUNT(*) AS mismatched_orders FROM orders o JOIN (SELECT order_id, SUM(line_amount) s FROM order_details GROUP BY order_id) d USING(order_id) WHERE ABS(o.order_amount-d.s)>0.01;
-- @D03 Refund must not exceed order amount (expect 0)
SELECT COUNT(*) AS over_refunds FROM refunds rf JOIN orders o USING(order_id) WHERE rf.refund_amount>o.order_amount+0.01;
-- @D04 Duplicate refund references (expect 0)
SELECT COUNT(*)-COUNT(DISTINCT refund_ref) AS duplicate_refs FROM refunds;
-- @D05 Cancelled orders must have no shipment (expect 0)
SELECT COUNT(*) AS cancelled_with_shipment FROM orders o JOIN shipments s USING(order_id) WHERE o.order_status='Cancelled';
