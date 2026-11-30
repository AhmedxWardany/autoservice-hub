-- ============================================================
-- Phase 3 - Section 7: Appointments
-- Auto Service Center Management System (PostgreSQL)
-- ============================================================

-- Query 1: Detailed Appointment Schedule Within a Date Range (Appointments)
SELECT 
    a.app_id,
    a.app_date,
    a.shift,
    a.status,
    b.branch_name,
    v.plate_no,
    c.name AS customer_name
FROM appointment a
JOIN branch b ON a.branch_id = b.branch_id
JOIN vehicle v ON a.vehicle_id = v.vehicle_id
JOIN customer c ON v.cust_id = c.cust_id
WHERE a.app_date BETWEEN '2026-11-20' AND '2026-11-26'
ORDER BY a.app_date ASC, a.shift ASC;

-- Query 2: Appointment Distribution by Branch, Shift, and Status (Appointments)
SELECT 
    b.branch_name,
    a.shift,
    a.status,
    COUNT(a.app_id) AS total_appointments
FROM branch b
JOIN appointment a ON b.branch_id = a.branch_id
GROUP BY b.branch_name, a.shift, a.status
ORDER BY b.branch_name ASC, total_appointments DESC;

-- Query 3: Track Appointments and Linked Service Orders Using COALESCE (Appointments)
SELECT 
    a.app_id,
    a.app_date,
    a.status AS app_status,
    COALESCE(so.order_id, 'No Order Yet') AS order_id,
    COALESCE(so.status, 'N/A') AS order_status
FROM appointment a
LEFT JOIN service_order so ON a.app_id = so.app_id
ORDER BY a.app_date ASC;

-- Query 4: Vehicles with Scheduled Appointments Only (Excluding Walk-ins) (Appointments)
SELECT vehicle_id
FROM appointment
EXCEPT
SELECT vehicle_id
FROM service_order
WHERE app_id IS NULL
ORDER BY vehicle_id ASC;

-- Query 5: Cancel an Appointment and Update Its Linked Pending Service Order (Appointments)
UPDATE appointment
SET status = 'Cancelled'
WHERE app_id = 'APP-110';

UPDATE service_order
SET 
    status = 'Cancelled',
    notes = 'Cancelled by customer'
WHERE status = 'Pending'
  AND app_id IN (
      SELECT app_id
      FROM appointment
      WHERE status = 'Cancelled'
  );