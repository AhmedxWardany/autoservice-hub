-- ============================================================
-- Phase 3 - Section 10: Inventory
-- Auto Service Center Management System (PostgreSQL)
-- ============================================================

-- Query 1: Search Oil and Filter Spare Parts Within a Price Range (Inventory)
SELECT 
    part_id,
    part_name,
    category,
    unit_price,
    stock_qty
FROM spare_part
WHERE (part_name LIKE '%Oil%' OR part_name LIKE '%Filter%')
  AND unit_price BETWEEN 200.00 AND 1000.00
ORDER BY unit_price ASC;

-- Query 2: Critical Inventory Alert Report (Out of Stock vs. Low Stock) Using UNION (Inventory)
SELECT 
    part_id,
    part_name,
    stock_qty,
    reorder_level,
    'Out of Stock' AS stock_status
FROM spare_part
WHERE stock_qty = 0
UNION
SELECT 
    part_id,
    part_name,
    stock_qty,
    reorder_level,
    'Low Stock' AS stock_status
FROM spare_part
WHERE stock_qty > 0
  AND stock_qty <= reorder_level
ORDER BY stock_qty ASC;

-- Query 3: Spare Parts Usage and Revenue Analysis Including Unused Parts (Inventory)
SELECT 
    sp.part_id,
    sp.part_name,
    sp.category,
    COALESCE(SUM(op.quantity), 0) AS total_sold_qty,
    COALESCE(SUM(op.quantity * op.unit_price), 0.00) AS total_part_revenue
FROM spare_part sp
LEFT JOIN order_part op ON sp.part_id = op.part_id
GROUP BY sp.part_id, sp.part_name, sp.category
ORDER BY total_part_revenue DESC, sp.part_id ASC;

-- Query 4: Identify Unused Spare Parts in Inventory Using EXCEPT (Inventory)
SELECT part_id
FROM spare_part
EXCEPT
SELECT part_id
FROM order_part
ORDER BY part_id ASC;

-- Query 5: Restock Spare Parts Inventory After Supplier Delivery (Inventory)
UPDATE spare_part
SET stock_qty = stock_qty + 15
WHERE part_id = 'PRT-06';

UPDATE spare_part
SET stock_qty = stock_qty + 20
WHERE part_id = 'PRT-02';