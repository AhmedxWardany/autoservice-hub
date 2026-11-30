-- ============================================================
-- Phase 3 - Section 8: Service Orders
-- Auto Service Center Management System (PostgreSQL)
-- ============================================================

-- Query 1: Search Service Order Notes for Oil and Brake Issues Using LIKE (Service Orders)
SELECT 
    so.order_id,
    so.order_date,
    st.service_name,
    v.plate_no,
    b.branch_name,
    so.notes
FROM service_order so
JOIN service_type st ON so.service_id = st.service_id
JOIN vehicle v ON so.vehicle_id = v.vehicle_id
JOIN branch b ON so.branch_id = b.branch_id
WHERE so.notes LIKE '%oil%'
   OR so.notes LIKE '%brake%'
ORDER BY so.order_date ASC;

-- Query 2: Calculate Total Cost per Service Order (Service + Spare Parts) (Service Orders)
SELECT 
    so.order_id,
    st.service_name,
    st.price AS service_cost,
    COALESCE(SUM(op.quantity * op.unit_price), 0.00) AS parts_cost,
    st.price + COALESCE(SUM(op.quantity * op.unit_price), 0.00) AS total_cost
FROM service_order so
JOIN service_type st ON so.service_id = st.service_id
LEFT JOIN order_part op ON so.order_id = op.order_id
GROUP BY so.order_id, st.service_name, st.price
ORDER BY total_cost DESC;

-- Query 3: Analyze Active Service Revenue per Branch Using GROUP BY and HAVING (Service Orders)
SELECT 
    b.branch_name,
    COUNT(so.order_id) AS active_orders,
    SUM(st.price) AS service_revenue
FROM branch b
JOIN service_order so ON b.branch_id = so.branch_id
JOIN service_type st ON so.service_id = st.service_id
WHERE so.status <> 'Cancelled'
GROUP BY b.branch_name
HAVING SUM(st.price) > 5000
ORDER BY service_revenue DESC;

-- Query 4: Classify Service Orders by Source (Scheduled vs. Walk-in) Using UNION (Service Orders)
SELECT 
    order_id,
    order_date,
    status,
    'Scheduled' AS order_source
FROM service_order
WHERE app_id IS NOT NULL
UNION
SELECT 
    order_id,
    order_date,
    status,
    'Walk-in' AS order_source
FROM service_order
WHERE app_id IS NULL
ORDER BY order_id ASC;

-- Query 5: Mark an In-Progress Service Order as Completed and Update Notes (Service Orders)
UPDATE service_order
SET 
    status = 'Completed',
    notes = 'Rear alignment checked and completed'
WHERE order_id = 'ORD-006';