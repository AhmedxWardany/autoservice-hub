from db import fetch_all, execute_query


def get_spare_parts(search_name="", min_price=None, max_price=None, preset=""):
    """
    Query 1 (مع دعم العرض الكامل والبحث Case-Insensitive + نطاق سعري BETWEEN):
    لو اتبعت preset='oil_filter' بيطبق فلتر Oil/Filter من 200 لـ 1000 مباشرة.
    """
    query = """
        SELECT
            part_id,
            part_name,
            category,
            unit_price,
            stock_qty,
            reorder_level
        FROM spare_part
        WHERE 1 = 1
    """
    params = []

    if preset == "oil_filter":
        query += """
            AND (LOWER(part_name) LIKE %s OR LOWER(part_name) LIKE %s)
            AND unit_price BETWEEN %s AND %s
        """
        params.extend(["%oil%", "%filter%", 200.00, 1000.00])
    else:
        if search_name:
            query += " AND LOWER(part_name) LIKE %s"
            params.append(f"%{search_name.strip().lower()}%")

        if min_price is not None and max_price is not None:
            query += " AND unit_price BETWEEN %s AND %s"
            params.extend([min_price, max_price])
        elif min_price is not None:
            query += " AND unit_price >= %s"
            params.append(min_price)
        elif max_price is not None:
            query += " AND unit_price <= %s"
            params.append(max_price)

    query += " ORDER BY unit_price ASC, part_id ASC;"
    return fetch_all(query, tuple(params) if params else None)


def get_critical_stock_alerts():
    """
    Query 2: تقرير تنبيهات المخزون الحرجة (Out of Stock vs. Low Stock) باستخدام UNION.
    """
    query = """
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
    """
    return fetch_all(query)


def get_parts_usage_and_revenue():
    """
    Query 3: تحليل استهلاك وإيرادات قطع الغيار شاملة القطع غير المستخدمة (LEFT JOIN + COALESCE).
    """
    query = """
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
    """
    return fetch_all(query)


def get_unused_spare_parts():
    """
    Query 4: تحديد قطع الغيار غير المستخدمة في أي أمر شغل باستخدام EXCEPT.
    """
    query = """
        SELECT part_id
        FROM spare_part
        EXCEPT
        SELECT part_id
        FROM order_part
        ORDER BY part_id ASC;
    """
    return fetch_all(query)


def restock_spare_part(part_id, add_qty):
    """
    Query 5: تزويد رصيد قطعة غيار تراكمياً (stock_qty = stock_qty + %s).
    """
    query = """
        UPDATE spare_part
        SET stock_qty = stock_qty + %s
        WHERE part_id = %s;
    """
    return execute_query(query, (add_qty, part_id))


# ================= Helper Dropdown Query =================

def get_parts_dropdown():
    query = """
        SELECT part_id, part_name, stock_qty, reorder_level
        FROM spare_part
        ORDER BY part_id ASC;
    """
    return fetch_all(query)