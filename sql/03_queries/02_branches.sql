-- ============================================================
-- Phase 3 - Section 2: Branch Management Queries
-- Auto Service Center Management System (PostgreSQL)
-- ============================================================

-- Query 1: Branch Staffing & Monthly Payroll Summary (Branch Management)
SELECT 
    b.branch_id,
    b.branch_name,
    b.city,
    b.budget,
    COUNT(m.mech_id) AS mechanics_count,
    SUM(m.salary) AS total_monthly_payroll
FROM branch b
LEFT JOIN mechanic m ON b.branch_id = m.branch_id
GROUP BY b.branch_id, b.branch_name, b.city, b.budget
ORDER BY total_monthly_payroll DESC;

-- Query 2: Collected Revenue per Branch (Branch Management)
SELECT 
    b.branch_id,
    b.branch_name,
    SUM(p.amount) AS collected_revenue
FROM payment p
INNER JOIN service_order so ON p.order_id = so.order_id
INNER JOIN branch b ON b.branch_id = so.branch_id
WHERE p.payment_status = 'Paid'
GROUP BY b.branch_id, b.branch_name
ORDER BY collected_revenue DESC;

-- Query 3: Branches with Budget Above Company Average (Branch Management)
SELECT 
    branch_id,
    branch_name,
    city,
    budget
FROM branch
WHERE budget > (
    SELECT AVG(budget)
    FROM branch
)
ORDER BY budget DESC;

-- Query 4: Inactive Branches with Zero Service Orders (Branch Management)
SELECT 
    b.branch_id,
    b.branch_name,
    b.city
FROM branch b
LEFT JOIN service_order so ON b.branch_id = so.branch_id
WHERE so.order_id IS NULL;

-- Query 5: Increase Mansoura Branch Budget by 50,000 (Branch Management - DML)
UPDATE branch
SET budget = budget + 50000
WHERE branch_id = 'BR05';