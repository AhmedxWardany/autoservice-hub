from flask import Blueprint, render_template, request, redirect, url_for, flash
import psycopg2
from queries.vehicles_queries import (
    get_vehicles_registry,
    get_high_mileage_vehicles,
    get_vehicles_missing_mileage,
    get_vehicle_count_by_make,
    delete_vehicle,
    add_vehicle,
    update_vehicle,
    get_all_customers_simple,
)

vehicles_bp = Blueprint("vehicles", __name__, url_prefix="/vehicles")


@vehicles_bp.route("/", methods=["GET"])
def index():
    search_term = request.args.get("q", "").strip()
    min_mileage_raw = request.args.get("min_mileage", "100000").strip()

    try:
        min_mileage = int(min_mileage_raw) if min_mileage_raw else 100000
        if min_mileage < 0:
            min_mileage = 100000
    except ValueError:
        min_mileage = 100000

    try:
        vehicles = get_vehicles_registry(search_term if search_term else None)
        high_mileage = get_high_mileage_vehicles(min_mileage)
        missing_mileage = get_vehicles_missing_mileage()
        make_counts = get_vehicle_count_by_make()
        customers = get_all_customers_simple()
    except psycopg2.Error as e:
        flash(f"Database error while loading vehicles: {e.pgerror or str(e)}", "danger")
        vehicles = []
        high_mileage = []
        missing_mileage = []
        make_counts = []
        customers = []

    return render_template(
        "vehicles.html",
        active_page="vehicles",
        search_term=search_term,
        min_mileage=min_mileage,
        vehicles=vehicles,
        high_mileage=high_mileage,
        missing_mileage=missing_mileage,
        make_counts=make_counts,
        customers=customers,
    )


@vehicles_bp.route("/add", methods=["POST"])
def add():
    vehicle_id = request.form.get("vehicle_id", "").strip().upper()
    plate_no = request.form.get("plate_no", "").strip()
    make = request.form.get("make", "").strip()
    model = request.form.get("model", "").strip()
    model_year_raw = request.form.get("model_year", "").strip()
    mileage_raw = request.form.get("mileage", "").strip()
    cust_id = request.form.get("cust_id", "").strip()

    if not vehicle_id or not plate_no or not make or not model or not model_year_raw or not cust_id:
        flash("Please fill in all required fields (mileage is optional).", "warning")
        return redirect(url_for("vehicles.index"))

    try:
        model_year = int(model_year_raw)
        mileage = int(mileage_raw) if mileage_raw != "" else None
        if mileage is not None and mileage < 0:
            flash("Mileage cannot be negative.", "warning")
            return redirect(url_for("vehicles.index"))

        add_vehicle(vehicle_id, plate_no, make, model, model_year, mileage, cust_id)
        flash(f"Vehicle '{make} {model}' ({vehicle_id}) registered successfully.", "success")
    except ValueError:
        flash("Invalid number for Model Year or Mileage.", "danger")
    except psycopg2.errors.UniqueViolation:
        flash(f"Duplicate entry: Vehicle ID '{vehicle_id}' or Plate No '{plate_no}' already exists.", "danger")
    except psycopg2.errors.ForeignKeyViolation:
        flash("Selected owner (customer) does not exist.", "danger")
    except psycopg2.errors.CheckViolation:
        flash("Vehicle data violates database constraints (check year or mileage).", "danger")
    except psycopg2.Error as e:
        flash(f"Database error: {e.pgerror or str(e)}", "danger")

    return redirect(url_for("vehicles.index"))


@vehicles_bp.route("/update", methods=["POST"])
def edit():
    vehicle_id = request.form.get("vehicle_id", "").strip()
    plate_no = request.form.get("plate_no", "").strip()
    make = request.form.get("make", "").strip()
    model = request.form.get("model", "").strip()
    model_year_raw = request.form.get("model_year", "").strip()
    mileage_raw = request.form.get("mileage", "").strip()
    cust_id = request.form.get("cust_id", "").strip()

    if not vehicle_id or not plate_no or not make or not model or not model_year_raw or not cust_id:
        flash("Please select a vehicle and fill in all required fields.", "warning")
        return redirect(url_for("vehicles.index"))

    try:
        model_year = int(model_year_raw)
        mileage = int(mileage_raw) if mileage_raw != "" else None
        if mileage is not None and mileage < 0:
            flash("Mileage cannot be negative.", "warning")
            return redirect(url_for("vehicles.index"))

        affected = update_vehicle(vehicle_id, plate_no, make, model, model_year, mileage, cust_id)
        if affected > 0:
            flash(f"Vehicle {vehicle_id} updated successfully.", "success")
        else:
            flash(f"Vehicle {vehicle_id} not found.", "warning")
    except ValueError:
        flash("Invalid number for Model Year or Mileage.", "danger")
    except psycopg2.errors.UniqueViolation:
        flash(f"Update failed: Plate No '{plate_no}' already belongs to another vehicle.", "danger")
    except psycopg2.errors.ForeignKeyViolation:
        flash("Selected owner (customer) does not exist.", "danger")
    except psycopg2.errors.CheckViolation:
        flash("Update rejected: year or mileage violates database constraints.", "danger")
    except psycopg2.Error as e:
        flash(f"Database error: {e.pgerror or str(e)}", "danger")

    return redirect(url_for("vehicles.index"))


@vehicles_bp.route("/delete/<vehicle_id>", methods=["POST"])
def remove(vehicle_id):
    try:
        affected = delete_vehicle(vehicle_id)
        if affected > 0:
            flash(f"Vehicle {vehicle_id} removed successfully.", "success")
        else:
            flash(f"Vehicle {vehicle_id} not found.", "warning")
    except psycopg2.errors.ForeignKeyViolation:
        flash(
            f"Cannot delete vehicle {vehicle_id}: it is linked to existing service orders or appointments.",
            "danger",
        )
    except psycopg2.Error as e:
        flash(f"Database error: {e.pgerror or str(e)}", "danger")

    return redirect(url_for("vehicles.index"))