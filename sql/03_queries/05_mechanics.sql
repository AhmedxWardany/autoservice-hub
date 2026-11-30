-- ============================================================
-- Phase 3 - Section 5: Mechanics Management Queries
-- Auto Service Center Management System (PostgreSQL)
-- ============================================================

-- Query 1: Mechanics and Their Direct Supervisors (Mechanics Management - Self-Join)
SELECT 
    m.mech_id,
    m.name AS mechanic_name,
    m.specialty,
    sup.name AS supervisor_name
FROM mechanic m
LEFT JOIN mechanic sup ON m.supervisor_id = sup.mech_id
ORDER BY m.mech_id ASC;

-- Query 2: Mechanic Workload and Total Hours Worked (Mechanics Management)
SELECT 
    m.mech_id,
    m.name,
    m.specialty,
    COUNT(w.order_id) AS orders_count,
    SUM(w.hours_worked) AS total_hours_worked
FROM mechanic m
LEFT JOIN works_on w ON m.mech_id = w.mech_id
GROUP BY m.mech_id, m.name, m.specialty
ORDER BY total_hours_worked DESC;

-- Query 3: Trainee Mechanics Without Assigned Salary (Mechanics Management)
SELECT 
    m.mech_id,
    m.name AS trainee_name,
    m.specialty,
    m.hire_date,
    b.branch_name,
    sup.name AS supervisor_name
FROM mechanic m
INNER JOIN branch b ON m.branch_id = b.branch_id
LEFT JOIN mechanic sup ON m.supervisor_id = sup.mech_id
WHERE m.salary IS NULL
ORDER BY m.hire_date ASC;

-- Query 4: Mechanics Count and Salary Statistics by Specialty (Mechanics Management)
SELECT 
    specialty,
    COUNT(mech_id) AS total_mechanics,
    COUNT(salary) AS salaried_mechanics,
    AVG(salary) AS avg_salary,
    MAX(salary) AS max_salary
FROM mechanic
GROUP BY specialty
ORDER BY avg_salary DESC;

-- Query 5: Assign Salary to Trainee Mechanic After Probation (Mechanics Management - DML)
UPDATE mechanic
SET salary = 9500.00
WHERE mech_id = 'M1007';