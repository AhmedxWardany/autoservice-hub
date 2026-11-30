-- ============================================================
-- Phase 3 - Section 4: Vehicle Management Queries
-- Auto Service Center Management System (PostgreSQL)
-- ============================================================

-- Query 1: Vehicle Registry with Owner Details (Vehicle Management)
SELECT 
    v.vehicle_id,
    v.plate_no,
    v.make,
    v.model,
    v.model_year,
    v.mileage,
    c.name AS owner_name,
    c.phone AS owner_phone
FROM vehicle v
INNER JOIN customer c ON v.cust_id = c.cust_id
ORDER BY v.model_year DESC;

-- Query 2: High-Mileage Vehicles Over 100,000 km (Vehicle Management)
SELECT 
    vehicle_id,
    plate_no,
    make,
    model,
    model_year,
    mileage
FROM vehicle
WHERE mileage > 100000
ORDER BY mileage DESC;

-- Query 3: Vehicles with Missing Mileage Readings (Vehicle Management)
SELECT 
    v.vehicle_id,
    v.plate_no,
    v.make,
    v.model,
    c.name AS owner_name,
    c.phone AS owner_phone
FROM vehicle v
INNER JOIN customer c ON v.cust_id = c.cust_id
WHERE v.mileage IS NULL;

-- Query 4: Vehicle Count by Make (Vehicle Management)
SELECT 
    make,
    COUNT(vehicle_id) AS vehicles_count
FROM vehicle
GROUP BY make
ORDER BY vehicles_count DESC;

-- Query 5: Remove an Unserviced Vehicle Registered by Mistake (Vehicle Management - DML)
DELETE FROM vehicle
WHERE vehicle_id = 'V013';