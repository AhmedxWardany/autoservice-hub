-- ============================================================
-- Phase 3 - Section 1: Dashboard Queries
-- Auto Service Center Management System (PostgreSQL)
-- ============================================================

-- Query 1: Total Collected Revenue & Paid Transactions (Dashboard KPI)
SELECT 
    COUNT(payment_id) AS total_paid_transactions,
    SUM(amount) AS total_revenue
FROM payment
WHERE payment_status = 'Paid';

-- Query 2: Service Orders Breakdown by Status (Dashboard Chart)
SELECT 
    status,
    COUNT(order_id) AS orders_count
FROM service_order
GROUP BY status
ORDER BY orders_count DESC;

-- Query 3: Branch Performance & Orders Count (Dashboard Overview)
SELECT 
    b.branch_id,
    b.branch_name,
    b.city,
    COUNT(so.order_id) AS total_orders
FROM branch b
LEFT JOIN service_order so ON b.branch_id = so.branch_id
GROUP BY b.branch_id, b.branch_name, b.city
ORDER BY total_orders DESC;

-- Query 4: Low & Out-of-Stock Spare Parts Alert (Dashboard Alert Widget)
SELECT 
    part_id,
    part_name,
    category,
    stock_qty,
    reorder_level
FROM spare_part
WHERE stock_qty <= reorder_level
ORDER BY stock_qty ASC;

-- Query 5: Top Requested Services Excluding Cancelled Orders (Dashboard Chart)
SELECT 
    st.service_id,
    st.service_name,
    st.price,
    COUNT(so.order_id) AS times_requested
FROM service_type st
INNER JOIN service_order so ON st.service_id = so.service_id
WHERE so.status <> 'Cancelled'
GROUP BY st.service_id, st.service_name, st.price
ORDER BY times_requested DESC;