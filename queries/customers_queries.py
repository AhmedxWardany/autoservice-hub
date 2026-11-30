from db import fetch_all, execute_query


# Query 1: Customer Directory with Favorite Branch (مع دعم البحث الاختياري)
def get_customers_directory(search_term=None):
    if search_term:
        like_pattern = f"%{search_term.strip().lower()}%"
        query = """
            SELECT 
                c.cust_id,
                c.name,
                c.phone,
                c.email,
                c.fav_branch,
                b.branch_name AS favorite_branch
            FROM customer c
            LEFT JOIN branch b ON c.fav_branch = b.branch_id
            WHERE LOWER(c.name) LIKE %s
               OR LOWER(c.phone) LIKE %s
               OR LOWER(c.cust_id) LIKE %s
               OR LOWER(b.branch_name) LIKE %s
            ORDER BY c.name ASC;
        """
        return fetch_all(query, (like_pattern, like_pattern, like_pattern, like_pattern))

    query = """
        SELECT 
            c.cust_id,
            c.name,
            c.phone,
            c.email,
            c.fav_branch,
            b.branch_name AS favorite_branch
        FROM customer c
        LEFT JOIN branch b ON c.fav_branch = b.branch_id
        ORDER BY c.name ASC;
    """
    return fetch_all(query)


# Query 2: Multi-Vehicle Customers
def get_multi_vehicle_customers(min_vehicles=1):
    query = """
        SELECT 
            c.cust_id,
            c.name,
            c.phone,
            COUNT(v.vehicle_id) AS vehicles_count
        FROM customer c
        INNER JOIN vehicle v ON c.cust_id = v.cust_id
        GROUP BY c.cust_id, c.name, c.phone
        HAVING COUNT(v.vehicle_id) > %s
        ORDER BY vehicles_count DESC;
    """
    return fetch_all(query, (min_vehicles,))


# Query 3: Customer Lifetime Spend (Paid only)
def get_customer_lifetime_spend():
    query = """
        SELECT 
            c.cust_id,
            c.name,
            c.phone,
            SUM(p.amount) AS total_paid
        FROM customer c
        INNER JOIN vehicle v ON c.cust_id = v.cust_id
        INNER JOIN service_order so ON v.vehicle_id = so.vehicle_id
        INNER JOIN payment p ON so.order_id = p.order_id
        WHERE p.payment_status = 'Paid'
        GROUP BY c.cust_id, c.name, c.phone
        ORDER BY total_paid DESC;
    """
    return fetch_all(query)


# Query 4: Customers Without Any Service History
def get_customers_without_service_history():
    query = """
        SELECT 
            c.cust_id,
            c.name,
            c.phone,
            v.plate_no
        FROM customer c
        LEFT JOIN vehicle v ON c.cust_id = v.cust_id
        LEFT JOIN service_order so ON v.vehicle_id = so.vehicle_id
        WHERE so.order_id IS NULL;
    """
    return fetch_all(query)


# Query 5 (DML): Register a New Customer
def register_customer(cust_id, name, phone, email, fav_branch):
    query = """
        INSERT INTO customer (cust_id, name, phone, email, fav_branch)
        VALUES (%s, %s, %s, %s, %s);
    """
    return execute_query(query, (cust_id, name, phone, email, fav_branch))


# CRUD Extra: Update Customer Info
def update_customer(cust_id, name, phone, email, fav_branch):
    query = """
        UPDATE customer
        SET name = %s,
            phone = %s,
            email = %s,
            fav_branch = %s
        WHERE cust_id = %s;
    """
    return execute_query(query, (name, phone, email, fav_branch, cust_id))


# CRUD Extra: Delete Customer
def delete_customer(cust_id):
    query = """
        DELETE FROM customer
        WHERE cust_id = %s;
    """
    return execute_query(query, (cust_id,))


# Helper: Fetch branches list for dropdowns
def get_all_branches_simple():
    query = """
        SELECT branch_id, branch_name
        FROM branch
        ORDER BY branch_name ASC;
    """
    return fetch_all(query)