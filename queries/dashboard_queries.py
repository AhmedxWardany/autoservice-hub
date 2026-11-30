from db import fetch_all, fetch_one


# Query 1 (from 01_dashboard.sql): Total Collected Revenue & Paid Transactions
def get_revenue_kpi():
    query = """
        SELECT
            COUNT(payment_id) AS total_paid_transactions,
            COALESCE(SUM(amount), 0) AS total_revenue
        FROM payment
        WHERE payment_status = 'Paid';
    """
    return fetch_one(query)


# Query 2 (from 01_dashboard.sql): Service Orders Breakdown by Status (Chart)
def get_orders_by_status():
    query = """
        SELECT
            status,
            COUNT(order_id) AS orders_count
        FROM service_order
        GROUP BY status
        ORDER BY orders_count DESC;
    """
    return fetch_all(query)


# Query 3 (from 01_dashboard.sql): Branch Performance & Orders Count
def get_branch_performance():
    query = """
        SELECT
            b.branch_id,
            b.branch_name,
            b.city,
            COUNT(so.order_id) AS total_orders
        FROM branch b
        LEFT JOIN service_order so ON b.branch_id = so.branch_id
        GROUP BY b.branch_id, b.branch_name, b.city
        ORDER BY total_orders DESC;
    """
    return fetch_all(query)


# Query 4 (from 01_dashboard.sql): Low & Out-of-Stock Spare Parts Alert
def get_low_stock_parts():
    query = """
        SELECT
            part_id,
            part_name,
            category,
            stock_qty,
            reorder_level
        FROM spare_part
        WHERE stock_qty <= reorder_level
        ORDER BY stock_qty ASC;
    """
    return fetch_all(query)


# Query 5 (from 01_dashboard.sql): Top Requested Services (Excluding Cancelled)
def get_top_services():
    query = """
        SELECT
            st.service_id,
            st.service_name,
            st.price,
            COUNT(so.order_id) AS times_requested
        FROM service_type st
        INNER JOIN service_order so ON st.service_id = so.service_id
        WHERE so.status <> 'Cancelled'
        GROUP BY st.service_id, st.service_name, st.price
        ORDER BY times_requested DESC;
    """
    return fetch_all(query)


# Complementary Query A: Active Orders & Scheduled Appointments KPIs
def get_operational_kpis():
    active_orders = fetch_one("""
        SELECT
            COUNT(order_id) AS active_count,
            COUNT(CASE WHEN status = 'In Progress' THEN 1 END) AS in_progress_count
        FROM service_order
        WHERE status IN ('Pending', 'In Progress');
    """)

    scheduled_apps = fetch_one("""
        SELECT COUNT(app_id) AS scheduled_count
        FROM appointment
        WHERE status = 'Scheduled';
    """)

    return {
        "active_orders": active_orders["active_count"] if active_orders else 0,
        "in_progress_orders": active_orders["in_progress_count"] if active_orders else 0,
        "scheduled_appointments": scheduled_apps["scheduled_count"] if scheduled_apps else 0,
    }


# Complementary Query B: Recent Service Orders (Multi-table INNER JOIN)
def get_recent_service_orders(limit=6):
    query = """
        SELECT
            so.order_id,
            c.name AS customer_name,
            st.service_name,
            b.branch_name,
            so.order_date,
            so.status
        FROM service_order so
        INNER JOIN vehicle v ON so.vehicle_id = v.vehicle_id
        INNER JOIN customer c ON v.cust_id = c.cust_id
        INNER JOIN service_type st ON so.service_id = st.service_id
        INNER JOIN branch b ON so.branch_id = b.branch_id
        ORDER BY so.order_date DESC, so.order_id DESC
        LIMIT %s;
    """
    return fetch_all(query, (limit,))