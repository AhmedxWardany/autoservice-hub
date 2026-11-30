from db import fetch_all, fetch_one, execute_query


def get_branch_scorecard():
    """Query 1: Executive Branch Performance Scorecard (No Fan-out)."""
    query = """
        SELECT 
            b.branch_id,
            b.branch_name,
            b.city,
            b.budget,
            (SELECT COUNT(m.mech_id)
             FROM mechanic m
             WHERE m.branch_id = b.branch_id) AS total_mechanics,
            COUNT(DISTINCT so.order_id) AS completed_orders,
            COALESCE(SUM(p.amount), 0.00) AS total_paid_revenue
        FROM branch b
        LEFT JOIN service_order so
            ON b.branch_id = so.branch_id AND so.status = 'Completed'
        LEFT JOIN payment p
            ON so.order_id = p.order_id AND p.payment_status = 'Paid'
        GROUP BY b.branch_id, b.branch_name, b.city, b.budget
        ORDER BY total_paid_revenue DESC, b.branch_id ASC;
    """
    return fetch_all(query)


def get_mechanic_productivity():
    """Query 2: Mechanic Productivity & Supervision Hierarchy (Self-Join)."""
    query = """
        SELECT 
            m.mech_id,
            m.name AS mechanic_name,
            m.specialty,
            COALESCE(sup.name, 'Top Supervisor') AS supervisor_name,
            COUNT(w.order_id) AS assigned_orders,
            COALESCE(SUM(w.hours_worked), 0.0) AS total_hours_worked
        FROM mechanic m
        LEFT JOIN mechanic sup ON m.supervisor_id = sup.mech_id
        LEFT JOIN works_on w ON m.mech_id = w.mech_id
        GROUP BY m.mech_id, m.name, m.specialty, sup.name
        ORDER BY total_hours_worked DESC, m.mech_id ASC;
    """
    return fetch_all(query)


def get_vip_customers():
    """Query 3: High-Value (VIP) Customers Spending Above Average."""
    query = """
        SELECT 
            c.cust_id,
            c.name AS customer_name,
            c.phone,
            COALESCE(b.branch_name, 'No Preference') AS preferred_branch,
            SUM(p.amount) AS total_spent
        FROM customer c
        LEFT JOIN branch b ON c.fav_branch = b.branch_id
        JOIN vehicle v ON c.cust_id = v.cust_id
        JOIN service_order so ON v.vehicle_id = so.vehicle_id
        JOIN payment p ON so.order_id = p.order_id
        WHERE p.payment_status = 'Paid'
        GROUP BY c.cust_id, c.name, c.phone, b.branch_name
        HAVING SUM(p.amount) > (
            SELECT AVG(amount)
            FROM payment
            WHERE payment_status = 'Paid'
        )
        ORDER BY total_spent DESC;
    """
    return fetch_all(query)


def get_avg_paid_payment():
    """Helper: Average paid payment amount to display the VIP threshold."""
    query = """
        SELECT COALESCE(AVG(amount), 0.00) AS avg_amount
        FROM payment
        WHERE payment_status = 'Paid';
    """
    return fetch_one(query)


def get_customer_activity_audit():
    """Query 4: Customer Activity Audit (Active vs. Inactive) using UNION."""
    query = """
        SELECT 
            c.cust_id,
            c.name AS customer_name,
            c.phone,
            COALESCE(c.email, 'No Email Provided') AS email,
            'Active Customer' AS activity_status
        FROM customer c
        WHERE c.cust_id IN (
            SELECT v.cust_id
            FROM vehicle v
            JOIN service_order so ON v.vehicle_id = so.vehicle_id
        )
        UNION
        SELECT 
            c.cust_id,
            c.name AS customer_name,
            c.phone,
            COALESCE(c.email, 'No Email Provided') AS email,
            'Inactive / New Lead' AS activity_status
        FROM customer c
        WHERE c.cust_id NOT IN (
            SELECT v.cust_id
            FROM vehicle v
            JOIN service_order so ON v.vehicle_id = so.vehicle_id
        )
        ORDER BY activity_status ASC, cust_id ASC;
    """
    return fetch_all(query)


def get_unlinked_cancelled_appointments():
    """Helper: Fetch cancelled appointments that have NO linked service order."""
    query = """
        SELECT a.*
        FROM appointment a
        WHERE a.status = 'Cancelled'
          AND a.app_id NOT IN (
              SELECT app_id
              FROM service_order
              WHERE app_id IS NOT NULL
          )
        ORDER BY a.app_id ASC;
    """
    return fetch_all(query)


def delete_unlinked_cancelled_appointment(app_id):
    """Query 5: Safe Delete for an unlinked cancelled appointment."""
    query = """
        DELETE FROM appointment
        WHERE app_id = %s
          AND status = 'Cancelled'
          AND app_id NOT IN (
              SELECT app_id
              FROM service_order
              WHERE app_id IS NOT NULL
          );
    """
    return execute_query(query, (app_id,))