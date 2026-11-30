from db import fetch_all, fetch_one, execute_query


# Query 1: Branch Staffing & Monthly Payroll Summary (مع دعم البحث الاختياري)
def get_branches_staffing_payroll(search_term=None):
    if search_term:
        like_pattern = f"%{search_term.strip().lower()}%"
        query = """
            SELECT 
                b.branch_id,
                b.branch_name,
                b.city,
                b.budget,
                COUNT(m.mech_id) AS mechanics_count,
                SUM(m.salary) AS total_monthly_payroll
            FROM branch b
            LEFT JOIN mechanic m ON b.branch_id = m.branch_id
            WHERE LOWER(b.branch_name) LIKE %s
               OR LOWER(b.city) LIKE %s
               OR LOWER(b.branch_id) LIKE %s
            GROUP BY b.branch_id, b.branch_name, b.city, b.budget
            ORDER BY total_monthly_payroll DESC;
        """
        return fetch_all(query, (like_pattern, like_pattern, like_pattern))

    query = """
        SELECT 
            b.branch_id,
            b.branch_name,
            b.city,
            b.budget,
            COUNT(m.mech_id) AS mechanics_count,
            SUM(m.salary) AS total_monthly_payroll
        FROM branch b
        LEFT JOIN mechanic m ON b.branch_id = m.branch_id
        GROUP BY b.branch_id, b.branch_name, b.city, b.budget
        ORDER BY total_monthly_payroll DESC;
    """
    return fetch_all(query)


# Query 2: Collected Revenue per Branch
def get_branch_collected_revenue():
    query = """
        SELECT 
            b.branch_id,
            b.branch_name,
            SUM(p.amount) AS collected_revenue
        FROM payment p
        INNER JOIN service_order so ON p.order_id = so.order_id
        INNER JOIN branch b ON b.branch_id = so.branch_id
        WHERE p.payment_status = 'Paid'
        GROUP BY b.branch_id, b.branch_name
        ORDER BY collected_revenue DESC;
    """
    return fetch_all(query)


# Query 3: Branches with Budget Above Company Average
def get_above_avg_budget_branches():
    query = """
        SELECT 
            branch_id,
            branch_name,
            city,
            budget
        FROM branch
        WHERE budget > (
            SELECT AVG(budget)
            FROM branch
        )
        ORDER BY budget DESC;
    """
    return fetch_all(query)


# Helper: Company Average Budget (عشان نعرضه في كارت الـ KPI)
def get_average_branch_budget():
    query = "SELECT AVG(budget) AS avg_budget FROM branch;"
    row = fetch_one(query)
    return row["avg_budget"] if row and row["avg_budget"] is not None else 0


# Query 4: Inactive Branches with Zero Service Orders
def get_inactive_branches():
    query = """
        SELECT 
            b.branch_id,
            b.branch_name,
            b.city
        FROM branch b
        LEFT JOIN service_order so ON b.branch_id = so.branch_id
        WHERE so.order_id IS NULL;
    """
    return fetch_all(query)


# Query 5 (DML): Increase Branch Budget by Dynamic Amount
def increase_branch_budget(branch_id, amount):
    query = """
        UPDATE branch
        SET budget = budget + %s
        WHERE branch_id = %s;
    """
    return execute_query(query, (amount, branch_id))


# CRUD Extra: Add New Branch
def create_branch(branch_id, branch_name, city, budget):
    query = """
        INSERT INTO branch (branch_id, branch_name, city, budget)
        VALUES (%s, %s, %s, %s);
    """
    return execute_query(query, (branch_id, branch_name, city, budget))


# CRUD Extra: Delete Branch
def delete_branch(branch_id):
    query = """
        DELETE FROM branch
        WHERE branch_id = %s;
    """
    return execute_query(query, (branch_id,))