from flask import Blueprint, render_template, request, redirect, url_for, flash
import psycopg2
from queries.customers_queries import (
    get_customers_directory,
    get_multi_vehicle_customers,
    get_customer_lifetime_spend,
    get_customers_without_service_history,
    register_customer,
    update_customer,
    delete_customer,
    get_all_branches_simple,
)

customers_bp = Blueprint("customers", __name__, url_prefix="/customers")


@customers_bp.route("/", methods=["GET"])
def index():
    search_term = request.args.get("q", "").strip()

    try:
        customers = get_customers_directory(search_term if search_term else None)
        multi_vehicle = get_multi_vehicle_customers(1)
        lifetime_spend = get_customer_lifetime_spend()
        no_service_history = get_customers_without_service_history()
        branches = get_all_branches_simple()
    except psycopg2.Error as e:
        flash(f"Database error while loading customers: {e.pgerror or str(e)}", "danger")
        customers = []
        multi_vehicle = []
        lifetime_spend = []
        no_service_history = []
        branches = []

    total_customers = len(customers)
    total_lifetime_revenue = sum((row["total_paid"] or 0) for row in lifetime_spend)

    return render_template(
        "customers.html",
        active_page="customers",
        search_term=search_term,
        customers=customers,
        multi_vehicle=multi_vehicle,
        lifetime_spend=lifetime_spend,
        no_service_history=no_service_history,
        branches=branches,
        total_customers=total_customers,
        total_lifetime_revenue=total_lifetime_revenue,
    )


@customers_bp.route("/add", methods=["POST"])
def add():
    cust_id = request.form.get("cust_id", "").strip().upper()
    name = request.form.get("name", "").strip()
    phone = request.form.get("phone", "").strip()
    email = request.form.get("email", "").strip() or None
    fav_branch = request.form.get("fav_branch", "").strip() or None

    if not cust_id or not name or not phone:
        flash("Customer ID, Name, and Phone are required.", "warning")
        return redirect(url_for("customers.index"))

    try:
        register_customer(cust_id, name, phone, email, fav_branch)
        flash(f"Customer '{name}' ({cust_id}) registered successfully.", "success")
    except psycopg2.errors.UniqueViolation:
        flash(f"Duplicate entry: Customer ID '{cust_id}', phone, or email already exists.", "danger")
    except psycopg2.errors.ForeignKeyViolation:
        flash("Selected favorite branch does not exist.", "danger")
    except psycopg2.Error as e:
        flash(f"Database error: {e.pgerror or str(e)}", "danger")

    return redirect(url_for("customers.index"))


@customers_bp.route("/update", methods=["POST"])
def edit():
    cust_id = request.form.get("cust_id", "").strip()
    name = request.form.get("name", "").strip()
    phone = request.form.get("phone", "").strip()
    email = request.form.get("email", "").strip() or None
    fav_branch = request.form.get("fav_branch", "").strip() or None

    if not cust_id or not name or not phone:
        flash("Please select a customer and fill in Name and Phone.", "warning")
        return redirect(url_for("customers.index"))

    try:
        affected = update_customer(cust_id, name, phone, email, fav_branch)
        if affected > 0:
            flash(f"Customer '{name}' ({cust_id}) updated successfully.", "success")
        else:
            flash(f"Customer {cust_id} was not found.", "warning")
    except psycopg2.errors.UniqueViolation:
        flash("Update failed: phone number or email already belongs to another customer.", "danger")
    except psycopg2.errors.ForeignKeyViolation:
        flash("Selected favorite branch does not exist.", "danger")
    except psycopg2.Error as e:
        flash(f"Database error: {e.pgerror or str(e)}", "danger")

    return redirect(url_for("customers.index"))


@customers_bp.route("/delete/<cust_id>", methods=["POST"])
def remove(cust_id):
    try:
        affected = delete_customer(cust_id)
        if affected > 0:
            flash(f"Customer {cust_id} deleted successfully.", "success")
        else:
            flash(f"Customer {cust_id} not found.", "warning")
    except psycopg2.errors.ForeignKeyViolation:
        flash(
            f"Cannot delete customer {cust_id}: they still have registered vehicles or appointments.",
            "danger",
        )
    except psycopg2.Error as e:
        flash(f"Database error: {e.pgerror or str(e)}", "danger")

    return redirect(url_for("customers.index"))