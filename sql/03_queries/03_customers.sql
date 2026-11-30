-- ============================================================
-- Phase 3 - Section 3: Customer Management Queries
-- Auto Service Center Management System (PostgreSQL)
-- ============================================================

-- Query 1: Customer Directory with Favorite Branch (Customer Management)
SELECT 
    c.cust_id,
    c.name,
    c.phone,
    c.email,
    b.branch_name AS favorite_branch
FROM customer c
LEFT JOIN branch b ON c.fav_branch = b.branch_id
ORDER BY c.name ASC;

-- Query 2: Multi-Vehicle Customers (Customer Management)
SELECT 
    c.cust_id,
    c.name,
    c.phone,
    COUNT(v.vehicle_id) AS vehicles_count
FROM customer c
INNER JOIN vehicle v ON c.cust_id = v.cust_id
GROUP BY c.cust_id, c.name, c.phone
HAVING COUNT(v.vehicle_id) > 1
ORDER BY vehicles_count DESC;

-- Query 3: Customer Lifetime Spend (Customer Management)
SELECT 
    c.cust_id,
    c.name,
    c.phone,
    SUM(p.amount) AS total_paid
FROM customer c
INNER JOIN vehicle v ON c.cust_id = v.cust_id
INNER JOIN service_order so ON v.vehicle_id = so.vehicle_id
INNER JOIN payment p ON so.order_id = p.order_id
WHERE p.payment_status = 'Paid'
GROUP BY c.cust_id, c.name, c.phone
ORDER BY total_paid DESC;

-- Query 4: Customers Without Any Service History (Customer Management)
SELECT 
    c.cust_id,
    c.name,
    c.phone,
    v.plate_no
FROM customer c
LEFT JOIN vehicle v ON c.cust_id = v.cust_id
LEFT JOIN service_order so ON v.vehicle_id = so.vehicle_id
WHERE so.order_id IS NULL;

-- Query 5: Register a New Customer (Customer Management - DML)
INSERT INTO customer (cust_id, name, phone, email, fav_branch)
VALUES ('C011', 'Youssef Tamer', '01087654321', NULL, 'BR01');