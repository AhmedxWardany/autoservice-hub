from db import fetch_all, fetch_one, execute_query


def get_mechanics_with_supervisors(search_term=""):
    """
    Query 1 (Self-Join) + بيانات الفرع والراتب وتاريخ التعيين + دعم البحث بـ LOWER/LIKE.
    """
    base_query = """
        SELECT
            m.mech_id,
            m.name AS mechanic_name,
            m.specialty,
            m.hire_date,
            m.salary,
            m.branch_id,
            b.branch_name,
            m.supervisor_id,
            sup.name AS supervisor_name
        FROM mechanic m
        INNER JOIN branch b ON m.branch_id = b.branch_id
        LEFT JOIN mechanic sup ON m.supervisor_id = sup.mech_id
    """
    if search_term:
        pattern = f"%{search_term.strip().lower()}%"
        query = (
            base_query
            + """
            WHERE LOWER(m.mech_id) LIKE %s
               OR LOWER(m.name) LIKE %s
               OR LOWER(m.specialty) LIKE %s
               OR LOWER(b.branch_name) LIKE %s
               OR LOWER(COALESCE(sup.name, '')) LIKE %s
            ORDER BY m.mech_id ASC;
            """
        )
        return fetch_all(query, (pattern, pattern, pattern, pattern, pattern))

    return fetch_all(base_query + " ORDER BY m.mech_id ASC;")


def get_mechanic_workload():
    """
    Query 2: إنتاجية الفنيين وإجمالي ساعات العمل.
    استخدام COALESCE عشان الفنيين اللي بدون ساعات ياخدوا 0 وما يظهروش فوق مع DESC.
    """
    query = """
        SELECT
            m.mech_id,
            m.name,
            m.specialty,
            COUNT(w.order_id) AS orders_count,
            COALESCE(SUM(w.hours_worked), 0) AS total_hours_worked
        FROM mechanic m
        LEFT JOIN works_on w ON m.mech_id = w.mech_id
        GROUP BY m.mech_id, m.name, m.specialty
        ORDER BY total_hours_worked DESC, m.mech_id ASC;
    """
    return fetch_all(query)


def get_trainee_mechanics():
    """
    Query 3: الفنيين المتدربين اللي لسه مالهمش راتب (salary IS NULL).
    """
    query = """
        SELECT
            m.mech_id,
            m.name AS trainee_name,
            m.specialty,
            m.hire_date,
            b.branch_name,
            sup.name AS supervisor_name
        FROM mechanic m
        INNER JOIN branch b ON m.branch_id = b.branch_id
        LEFT JOIN mechanic sup ON m.supervisor_id = sup.mech_id
        WHERE m.salary IS NULL
        ORDER BY m.hire_date ASC;
    """
    return fetch_all(query)


def get_specialty_salary_stats():
    """
    Query 4: عدد الفنيين وإحصائيات الرواتب حسب التخصص.
    """
    query = """
        SELECT
            specialty,
            COUNT(mech_id) AS total_mechanics,
            COUNT(salary) AS salaried_mechanics,
            COALESCE(AVG(salary), 0) AS avg_salary,
            COALESCE(MAX(salary), 0) AS max_salary
        FROM mechanic
        GROUP BY specialty
        ORDER BY avg_salary DESC, specialty ASC;
    """
    return fetch_all(query)


def assign_trainee_salary(mech_id, salary):
    """
    Query 5 (DML): تعيين راتب لفني متدرب بعد اجتياز فترة التدريب.
    """
    query = """
        UPDATE mechanic
        SET salary = %s
        WHERE mech_id = %s;
    """
    return execute_query(query, (salary, mech_id))


def get_mechanic_by_id(mech_id):
    """جلب بيانات فني واحد للتعديل."""
    query = """
        SELECT mech_id, name, specialty, hire_date, salary, branch_id, supervisor_id
        FROM mechanic
        WHERE mech_id = %s;
    """
    return fetch_one(query, (mech_id,))


def add_mechanic(mech_id, name, specialty, hire_date, salary, branch_id, supervisor_id):
    """إضافة فني جديد (الراتب والمشرف يقبلوا NULL)."""
    query = """
        INSERT INTO mechanic (mech_id, name, specialty, hire_date, salary, branch_id, supervisor_id)
        VALUES (%s, %s, %s, %s, %s, %s, %s);
    """
    return execute_query(
        query, (mech_id, name, specialty, hire_date, salary, branch_id, supervisor_id)
    )


def update_mechanic(mech_id, name, specialty, hire_date, salary, branch_id, supervisor_id):
    """تعديل بيانات فني موجود."""
    query = """
        UPDATE mechanic
        SET name = %s,
            specialty = %s,
            hire_date = %s,
            salary = %s,
            branch_id = %s,
            supervisor_id = %s
        WHERE mech_id = %s;
    """
    return execute_query(
        query, (name, specialty, hire_date, salary, branch_id, supervisor_id, mech_id)
    )


def delete_mechanic(mech_id):
    """حذف فني."""
    query = "DELETE FROM mechanic WHERE mech_id = %s;"
    return execute_query(query, (mech_id,))


def get_branches_dropdown():
    """جلب الفروع للـ Dropdown."""
    query = "SELECT branch_id, branch_name FROM branch ORDER BY branch_name ASC;"
    return fetch_all(query)


def get_supervisors_dropdown():
    """جلب الفنيين لاختيار المشرف في الـ Dropdown."""
    query = "SELECT mech_id, name, specialty FROM mechanic ORDER BY name ASC;"
    return fetch_all(query)