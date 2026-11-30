from db import fetch_all, execute_query


# Query 1: Vehicle Registry with Owner Details (مع دعم البحث الاختياري)
def get_vehicles_registry(search_term=None):
    if search_term:
        like_pattern = f"%{search_term.strip().lower()}%"
        query = """
            SELECT 
                v.vehicle_id,
                v.plate_no,
                v.make,
                v.model,
                v.model_year,
                v.mileage,
                v.cust_id,
                c.name AS owner_name,
                c.phone AS owner_phone
            FROM vehicle v
            INNER JOIN customer c ON v.cust_id = c.cust_id
            WHERE LOWER(v.vehicle_id) LIKE %s
               OR LOWER(v.plate_no) LIKE %s
               OR LOWER(v.make) LIKE %s
               OR LOWER(v.model) LIKE %s
               OR LOWER(c.name) LIKE %s
            ORDER BY v.model_year DESC;
        """
        return fetch_all(
            query,
            (like_pattern, like_pattern, like_pattern, like_pattern, like_pattern),
        )

    query = """
        SELECT 
            v.vehicle_id,
            v.plate_no,
            v.make,
            v.model,
            v.model_year,
            v.mileage,
            v.cust_id,
            c.name AS owner_name,
            c.phone AS owner_phone
        FROM vehicle v
        INNER JOIN customer c ON v.cust_id = c.cust_id
        ORDER BY v.model_year DESC;
    """
    return fetch_all(query)


# Query 2: High-Mileage Vehicles Over Dynamic Threshold (default 100,000 km)
def get_high_mileage_vehicles(min_mileage=100000):
    query = """
        SELECT 
            vehicle_id,
            plate_no,
            make,
            model,
            model_year,
            mileage
        FROM vehicle
        WHERE mileage > %s
        ORDER BY mileage DESC;
    """
    return fetch_all(query, (min_mileage,))


# Query 3: Vehicles with Missing Mileage Readings
def get_vehicles_missing_mileage():
    query = """
        SELECT 
            v.vehicle_id,
            v.plate_no,
            v.make,
            v.model,
            c.name AS owner_name,
            c.phone AS owner_phone
        FROM vehicle v
        INNER JOIN customer c ON v.cust_id = c.cust_id
        WHERE v.mileage IS NULL;
    """
    return fetch_all(query)


# Query 4: Vehicle Count by Make
def get_vehicle_count_by_make():
    query = """
        SELECT 
            make,
            COUNT(vehicle_id) AS vehicles_count
        FROM vehicle
        GROUP BY make
        ORDER BY vehicles_count DESC;
    """
    return fetch_all(query)


# Query 5 (DML): Remove an Unserviced Vehicle
def delete_vehicle(vehicle_id):
    query = """
        DELETE FROM vehicle
        WHERE vehicle_id = %s;
    """
    return execute_query(query, (vehicle_id,))


# CRUD Extra: Register a New Vehicle
def add_vehicle(vehicle_id, plate_no, make, model, model_year, mileage, cust_id):
    query = """
        INSERT INTO vehicle (vehicle_id, plate_no, make, model, model_year, mileage, cust_id)
        VALUES (%s, %s, %s, %s, %s, %s, %s);
    """
    return execute_query(
        query, (vehicle_id, plate_no, make, model, model_year, mileage, cust_id)
    )


# CRUD Extra: Update Vehicle Details / Mileage
def update_vehicle(vehicle_id, plate_no, make, model, model_year, mileage, cust_id):
    query = """
        UPDATE vehicle
        SET plate_no = %s,
            make = %s,
            model = %s,
            model_year = %s,
            mileage = %s,
            cust_id = %s
        WHERE vehicle_id = %s;
    """
    return execute_query(
        query, (plate_no, make, model, model_year, mileage, cust_id, vehicle_id)
    )


# Helper: Fetch Customers for Owner Dropdown
def get_all_customers_simple():
    query = """
        SELECT cust_id, name, phone
        FROM customer
        ORDER BY name ASC;
    """
    return fetch_all(query)