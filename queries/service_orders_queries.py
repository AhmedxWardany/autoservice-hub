from db import fetch_all, execute_query


def get_all_service_orders(search_note="", preset=""):
    """
    Query 1 (مع تطويرها للعرض الشامل والبحث Case-Insensitive):
    بتجيب أوامر الشغل وتدعم البحث في الملاحظات بـ LOWER(so.notes) LIKE %s
    أو الفلتر السريع لمشاكل الزيت والفرامل (oil / brake).
    """
    base_query = """
        SELECT
            so.order_id,
            so.order_date,
            so.status,
            so.app_id,
            st.service_name,
            v.plate_no,
            c.name AS customer_name,
            b.branch_name,
            COALESCE(so.notes, '') AS notes
        FROM service_order so
        JOIN service_type st ON so.service_id = st.service_id
        JOIN vehicle v ON so.vehicle_id = v.vehicle_id
        JOIN customer c ON v.cust_id = c.cust_id
        JOIN branch b ON so.branch_id = b.branch_id
    """

    if preset == "oil_brake":
        query = (
            base_query
            + """
            WHERE LOWER(COALESCE(so.notes, '')) LIKE %s
               OR LOWER(COALESCE(so.notes, '')) LIKE %s
            ORDER BY so.order_date ASC, so.order_id ASC;
            """
        )
        return fetch_all(query, ("%oil%", "%brake%"))

    if search_note:
        like_term = f"%{search_note.strip().lower()}%"
        query = (
            base_query
            + """
            WHERE LOWER(COALESCE(so.notes, '')) LIKE %s
            ORDER BY so.order_date ASC, so.order_id ASC;
            """
        )
        return fetch_all(query, (like_term,))

    query = base_query + " ORDER BY so.order_date DESC, so.order_id DESC;"
    return fetch_all(query)


def get_orders_total_cost():
    """
    Query 2: حساب التكلفة الإجمالية لكل أمر شغل (سعر الخدمة + قطع الغيار بـ COALESCE).
    """
    query = """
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
    """
    return fetch_all(query)


def get_branch_active_revenue(min_revenue=5000.0):
    """
    Query 3: تحليل إيرادات الخدمات الفعالة لكل فرع باستخدام GROUP BY و HAVING.
    """
    query = """
        SELECT
            b.branch_name,
            COUNT(so.order_id) AS active_orders,
            SUM(st.price) AS service_revenue
        FROM branch b
        JOIN service_order so ON b.branch_id = so.branch_id
        JOIN service_type st ON so.service_id = st.service_id
        WHERE so.status <> 'Cancelled'
        GROUP BY b.branch_name
        HAVING SUM(st.price) > %s
        ORDER BY service_revenue DESC;
    """
    return fetch_all(query, (min_revenue,))


def get_orders_by_source():
    """
    Query 4: تصنيف أوامر الشغل حسب المصدر (Scheduled vs. Walk-in) باستخدام UNION.
    """
    query = """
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
    """
    return fetch_all(query)


def complete_service_order(order_id, notes):
    """
    Query 5: تحويل أمر شغل In Progress إلى Completed مع تحديث الملاحظات.
    """
    query = """
        UPDATE service_order
        SET
            status = 'Completed',
            notes = %s
        WHERE order_id = %s;
    """
    return execute_query(query, (notes, order_id))


def create_service_order(order_id, vehicle_id, service_id, branch_id, app_id, order_date, status, notes):
    """
    إضافة أمر شغل جديد (مع دعم app_id = NULL لحالات الـ Walk-in).
    """
    query = """
        INSERT INTO service_order (
            order_id, vehicle_id, service_id, branch_id, app_id, order_date, status, notes
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s);
    """
    return execute_query(
        query,
        (order_id, vehicle_id, service_id, branch_id, app_id, order_date, status, notes),
    )


# ================= Helper Dropdown Queries =================

def get_vehicles_dropdown():
    query = """
        SELECT v.vehicle_id, v.plate_no, c.name AS customer_name
        FROM vehicle v
        JOIN customer c ON v.cust_id = c.cust_id
        ORDER BY v.vehicle_id ASC;
    """
    return fetch_all(query)


def get_services_dropdown():
    query = """
        SELECT service_id, service_name, price
        FROM service_type
        ORDER BY service_id ASC;
    """
    return fetch_all(query)


def get_branches_dropdown():
    query = """
        SELECT branch_id, branch_name
        FROM branch
        ORDER BY branch_id ASC;
    """
    return fetch_all(query)


def get_appointments_dropdown():
    query = """
        SELECT app_id
        FROM appointment
        ORDER BY app_id ASC;
    """
    return fetch_all(query)