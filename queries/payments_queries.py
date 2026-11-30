from db import fetch_all, execute_query


def get_payments(start_date="", end_date="", status_filter=""):
    """
    Query 1 (مع دعم العرض الكامل عشان الدفعات الـ Pending تظهر لزر Confirm Paid):
    لو اتبعت تاريخين بتفلتر بـ BETWEEN، ولو اتبعت حالة (مثل Paid) بتفلتر بيها.
    """
    query = """
        SELECT
            p.payment_id,
            p.payment_date,
            p.amount,
            p.payment_method,
            p.payment_status,
            so.order_id,
            c.name AS customer_name
        FROM payment p
        JOIN service_order so ON p.order_id = so.order_id
        JOIN vehicle v ON so.vehicle_id = v.vehicle_id
        JOIN customer c ON v.cust_id = c.cust_id
        WHERE 1 = 1
    """
    params = []

    if status_filter:
        query += " AND p.payment_status = %s"
        params.append(status_filter)

    if start_date and end_date:
        query += " AND p.payment_date BETWEEN %s AND %s"
        params.extend([start_date, end_date])
    elif start_date:
        query += " AND p.payment_date >= %s"
        params.append(start_date)
    elif end_date:
        query += " AND p.payment_date <= %s"
        params.append(end_date)

    query += " ORDER BY p.payment_date DESC, p.amount DESC;"
    return fetch_all(query, tuple(params) if params else None)


def get_revenue_by_payment_method(min_collected=6000.0):
    """
    Query 2: تحليل الإيرادات حسب وسيلة الدفع باستخدام GROUP BY و HAVING.
    """
    query = """
        SELECT
            payment_method,
            COUNT(payment_id) AS total_transactions,
            SUM(amount) AS total_collected,
            AVG(amount) AS avg_transaction_amount
        FROM payment
        WHERE payment_status = 'Paid'
        GROUP BY payment_method
        HAVING SUM(amount) > %s
        ORDER BY total_collected DESC;
    """
    return fetch_all(query, (min_collected,))


def get_unpaid_active_orders():
    """
    Query 3: كشف أوامر الشغل الفعالة غير المسددة باستخدام EXCEPT.
    """
    query = """
        SELECT order_id
        FROM service_order
        WHERE status <> 'Cancelled'
        EXCEPT
        SELECT order_id
        FROM payment
        ORDER BY order_id ASC;
    """
    return fetch_all(query)


def get_dual_method_paid_orders():
    """
    Query 4: الأوامر المدفوعة بوسيلتين (Cash و Instapay) باستخدام INTERSECT.
    """
    query = """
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
    """
    return fetch_all(query)


def create_payment(payment_id, order_id, payment_date, amount, payment_method, payment_status):
    """
    Query 5 (الجزء الأول): تسجيل دفعة جديدة.
    """
    query = """
        INSERT INTO payment (
            payment_id, order_id, payment_date, amount, payment_method, payment_status
        )
        VALUES (%s, %s, %s, %s, %s, %s);
    """
    return execute_query(
        query,
        (payment_id, order_id, payment_date, amount, payment_method, payment_status),
    )


def confirm_pending_payment(payment_id):
    """
    Query 5 (الجزء الثاني): تحويل دفعة Pending إلى Paid.
    """
    query = """
        UPDATE payment
        SET payment_status = 'Paid'
        WHERE payment_id = %s
          AND payment_status = 'Pending';
    """
    return execute_query(query, (payment_id,))


# ================= Helper Dropdown Query =================

def get_service_orders_dropdown():
    query = """
        SELECT so.order_id, so.status, c.name AS customer_name
        FROM service_order so
        JOIN vehicle v ON so.vehicle_id = v.vehicle_id
        JOIN customer c ON v.cust_id = c.cust_id
        ORDER BY so.order_id ASC;
    """
    return fetch_all(query)