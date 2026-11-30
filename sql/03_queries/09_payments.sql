-- ============================================================
-- Phase 3 - Section 9: Payments
-- Auto Service Center Management System (PostgreSQL)
-- ============================================================

-- Query 1: Paid Transactions Within a Specific Date Range with Customer Details (Payments)
SELECT 
    p.payment_id,
    p.payment_date,
    p.amount,
    p.payment_method,
    so.order_id,
    c.name AS customer_name
FROM payment p
JOIN service_order so ON p.order_id = so.order_id
JOIN vehicle v ON so.vehicle_id = v.vehicle_id
JOIN customer c ON v.cust_id = c.cust_id
WHERE p.payment_status = 'Paid'
  AND p.payment_date BETWEEN '2026-11-20' AND '2026-11-25'
ORDER BY p.payment_date ASC, p.amount DESC;

-- Query 2: Revenue Analysis by Payment Method Using GROUP BY and HAVING (Payments)
SELECT 
    payment_method,
    COUNT(payment_id) AS total_transactions,
    SUM(amount) AS total_collected,
    AVG(amount) AS avg_transaction_amount
FROM payment
WHERE payment_status = 'Paid'
GROUP BY payment_method
HAVING SUM(amount) > 6000
ORDER BY total_collected DESC;

-- Query 3: Identify Active Service Orders with No Payments Using EXCEPT (Payments)
SELECT order_id
FROM service_order
WHERE status <> 'Cancelled'
EXCEPT
SELECT order_id
FROM payment
ORDER BY order_id ASC;

-- Query 4: Find Service Orders Paid via Both Cash and Instapay Using INTERSECT (Payments)
SELECT order_id
FROM payment
WHERE payment_method = 'Cash'
  AND payment_status = 'Paid'
INTERSECT
SELECT order_id
FROM payment
WHERE payment_method = 'Instapay'
  AND payment_status = 'Paid'
ORDER BY order_id ASC;

-- Query 5: Record a New Payment and Confirm a Pending Payment (Payments)
INSERT INTO payment (payment_id, order_id, payment_date, amount, payment_method, payment_status)
VALUES ('PAY-012', 'ORD-012', '2026-11-26', 2400.00, 'Instapay', 'Paid');

UPDATE payment
SET payment_status = 'Paid'
WHERE payment_id = 'PAY-007';