from db import fetch_all, fetch_one, execute_query


def get_appointments_schedule(start_date="", end_date="", search_term=""):
    """
    Query 1: جدول المواعيد التفصيلي مع فلتر التاريخين (BETWEEN) والبحث بـ LOWER/LIKE.
    """
    base_query = """
        SELECT
            a.app_id,
            a.app_date,
            a.shift,
            a.status,
            a.branch_id,
            b.branch_name,
            a.vehicle_id,
            v.plate_no,
            c.name AS customer_name
        FROM appointment a
        JOIN branch b ON a.branch_id = b.branch_id
        JOIN vehicle v ON a.vehicle_id = v.vehicle_id
        JOIN customer c ON v.cust_id = c.cust_id
    """
    conditions = []
    params = []

    if start_date and end_date:
        conditions.append("a.app_date BETWEEN %s AND %s")
        params.extend([start_date, end_date])
    elif start_date:
        conditions.append("a.app_date >= %s")
        params.append(start_date)
    elif end_date:
        conditions.append("a.app_date <= %s")
        params.append(end_date)

    if search_term:
        pattern = f"%{search_term.strip().lower()}%"
        conditions.append(
            """(
                LOWER(a.app_id) LIKE %s
                OR LOWER(b.branch_name) LIKE %s
                OR LOWER(v.plate_no) LIKE %s
                OR LOWER(c.name) LIKE %s
                OR LOWER(a.status) LIKE %s
                OR LOWER(a.shift) LIKE %s
            )"""
        )
        params.extend([pattern, pattern, pattern, pattern, pattern, pattern])

    if conditions:
        base_query += " WHERE " + " AND ".join(conditions)

    base_query += " ORDER BY a.app_date ASC, a.shift ASC;"
    return fetch_all(base_query, tuple(params) if params else None)


def get_appointment_distribution():
    """
    Query 2: توزيع المواعيد حسب الفرع والشيفت والحالة.
    """
    query = """
        SELECT
            b.branch_name,
            a.shift,
            a.status,
            COUNT(a.app_id) AS total_appointments
        FROM branch b
        JOIN appointment a ON b.branch_id = a.branch_id
        GROUP BY b.branch_name, a.shift, a.status
        ORDER BY b.branch_name ASC, total_appointments DESC;
    """
    return fetch_all(query)


def get_appointments_with_orders():
    """
    Query 3: تتبع المواعيد وأوامر الشغل المرتبطة بيها باستخدام COALESCE.
    """
    query = """
        SELECT
            a.app_id,
            a.app_date,
            a.status AS app_status,
            COALESCE(so.order_id, 'No Order Yet') AS order_id,
            COALESCE(so.status, 'N/A') AS order_status
        FROM appointment a
        LEFT JOIN service_order so ON a.app_id = so.app_id
        ORDER BY a.app_date ASC, a.app_id ASC;
    """
    return fetch_all(query)


def get_scheduled_only_vehicles():
    """
    Query 4 (EXCEPT): العربيات اللي ليها مواعيد محجوزة فقط (بدون Walk-ins).
    """
    query = """
        SELECT vehicle_id
        FROM appointment
        EXCEPT
        SELECT vehicle_id
        FROM service_order
        WHERE app_id IS NULL
        ORDER BY vehicle_id ASC;
    """
    return fetch_all(query)


def cancel_appointment_and_pending_orders(app_id):
    """
    Query 5 (DML): إلغاء الموعد وتحديث أمر الشغل الـ Pending المرتبط بيه تلقائياً.
    """
    cancel_app_query = """
        UPDATE appointment
        SET status = 'Cancelled'
        WHERE app_id = %s;
    """
    updated_apps = execute_query(cancel_app_query, (app_id,))

    cancel_orders_query = """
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
    """
    updated_orders = execute_query(cancel_orders_query)
    return updated_apps, updated_orders


def get_appointment_by_id(app_id):
    """جلب بيانات موعد واحد للتعديل."""
    query = """
        SELECT app_id, app_date, shift, status, branch_id, vehicle_id
        FROM appointment
        WHERE app_id = %s;
    """
    return fetch_one(query, (app_id,))


def add_appointment(app_id, app_date, shift, status, branch_id, vehicle_id):
    """إضافة موعد جديد."""
    query = """
        INSERT INTO appointment (app_id, app_date, shift, status, branch_id, vehicle_id)
        VALUES (%s, %s, %s, %s, %s, %s);
    """
    return execute_query(
        query, (app_id, app_date, shift, status, branch_id, vehicle_id)
    )


def update_appointment(app_id, app_date, shift, status, branch_id, vehicle_id):
    """تعديل بيانات موعد موجود."""
    query = """
        UPDATE appointment
        SET app_date = %s,
            shift = %s,
            status = %s,
            branch_id = %s,
            vehicle_id = %s
        WHERE app_id = %s;
    """
    return execute_query(
        query, (app_date, shift, status, branch_id, vehicle_id, app_id)
    )


def delete_appointment(app_id):
    """حذف موعد."""
    query = "DELETE FROM appointment WHERE app_id = %s;"
    return execute_query(query, (app_id,))


def get_branches_dropdown():
    """جلب الفروع للـ Dropdown."""
    query = "SELECT branch_id, branch_name FROM branch ORDER BY branch_name ASC;"
    return fetch_all(query)


def get_vehicles_dropdown():
    """جلب العربيات مع اسم العميل للـ Dropdown."""
    query = """
        SELECT v.vehicle_id, v.plate_no, c.name AS customer_name
        FROM vehicle v
        JOIN customer c ON v.cust_id = c.cust_id
        ORDER BY v.vehicle_id ASC;
    """
    return fetch_all(query)