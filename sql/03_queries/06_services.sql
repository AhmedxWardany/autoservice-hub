-- ============================================================
-- Phase 3 - Section 6: Services Management Queries
-- Auto Service Center Management System (PostgreSQL)
-- ============================================================

-- Query 1: Service Catalog and Pricing (Services Management)
SELECT 
    service_id,
    service_name,
    price,
    est_hours
FROM service_type
ORDER BY price DESC;

-- Query 2: Most Requested Services (Services Management)
SELECT 
    st.service_id,
    st.service_name,
    st.price,
    COUNT(so.order_id) AS orders_count
FROM service_type st
LEFT JOIN service_order so ON st.service_id = so.service_id
GROUP BY st.service_id, st.service_name, st.price
ORDER BY orders_count DESC;

-- Query 3: Unrequested Services with Zero Orders (Services Management)
SELECT 
    st.service_id,
    st.service_name,
    st.price,
    st.est_hours
FROM service_type st
LEFT JOIN service_order so ON st.service_id = so.service_id
WHERE so.order_id IS NULL;

-- Query 4: Services Priced Above Company Average (Services Management - Subquery)
SELECT 
    service_id,
    service_name,
    price,
    est_hours
FROM service_type
WHERE price > (
    SELECT AVG(price)
    FROM service_type
)
ORDER BY price DESC;

-- Query 5: Add New Service Type to Catalog (Services Management - DML)
INSERT INTO service_type (service_id, service_name, price, est_hours)
VALUES ('SRV11', 'Wheel Alignment & Balancing', 450.00, 1.5);