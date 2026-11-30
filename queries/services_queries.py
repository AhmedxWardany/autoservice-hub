from db import fetch_all, fetch_one, execute_query


def get_all_services(search_term=""):
    """
    Query 1: كتالوج الخدمات والأسعار مع دعم البحث بـ LOWER/LIKE.
    """
    base_query = """
        SELECT
            service_id,
            service_name,
            price,
            est_hours
        FROM service_type
    """
    if search_term:
        pattern = f"%{search_term.strip().lower()}%"
        query = (
            base_query
            + """
            WHERE LOWER(service_id) LIKE %s
               OR LOWER(service_name) LIKE %s
            ORDER BY price DESC, service_id ASC;
            """
        )
        return fetch_all(query, (pattern, pattern))

    return fetch_all(base_query + " ORDER BY price DESC, service_id ASC;")


def get_most_requested_services():
    """
    Query 2: أكتر الخدمات طلباً بناءً على عدد أوامر الشغل المرتبطة بيها.
    """
    query = """
        SELECT
            st.service_id,
            st.service_name,
            st.price,
            COUNT(so.order_id) AS orders_count
        FROM service_type st
        LEFT JOIN service_order so ON st.service_id = so.service_id
        GROUP BY st.service_id, st.service_name, st.price
        ORDER BY orders_count DESC, st.service_id ASC;
    """
    return fetch_all(query)


def get_unrequested_services():
    """
    Query 3: الخدمات اللي مالهاش ولا أمر شغل (Zero Orders).
    """
    query = """
        SELECT
            st.service_id,
            st.service_name,
            st.price,
            st.est_hours
        FROM service_type st
        LEFT JOIN service_order so ON st.service_id = so.service_id
        WHERE so.order_id IS NULL
        ORDER BY st.service_id ASC;
    """
    return fetch_all(query)


def get_above_average_services():
    """
    Query 4 (Subquery): الخدمات اللي سعرها أعلى من متوسط أسعار الشركة.
    """
    query = """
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
        ORDER BY price DESC, service_id ASC;
    """
    return fetch_all(query)


def get_average_service_price():
    """جلب متوسط أسعار الخدمات لعرضه في الـ KPI."""
    query = "SELECT COALESCE(AVG(price), 0) AS avg_price FROM service_type;"
    row = fetch_one(query)
    return float(row["avg_price"]) if row else 0.0


def get_service_by_id(service_id):
    """جلب بيانات خدمة واحدة للتعديل."""
    query = """
        SELECT service_id, service_name, price, est_hours
        FROM service_type
        WHERE service_id = %s;
    """
    return fetch_one(query, (service_id,))


def add_service(service_id, service_name, price, est_hours):
    """
    Query 5 (DML): إضافة نوع خدمة جديد للكتالوج.
    """
    query = """
        INSERT INTO service_type (service_id, service_name, price, est_hours)
        VALUES (%s, %s, %s, %s);
    """
    return execute_query(query, (service_id, service_name, price, est_hours))


def update_service(service_id, service_name, price, est_hours):
    """تعديل بيانات خدمة موجودة."""
    query = """
        UPDATE service_type
        SET service_name = %s,
            price = %s,
            est_hours = %s
        WHERE service_id = %s;
    """
    return execute_query(query, (service_name, price, est_hours, service_id))


def delete_service(service_id):
    """حذف خدمة من الكتالوج."""
    query = "DELETE FROM service_type WHERE service_id = %s;"
    return execute_query(query, (service_id,))