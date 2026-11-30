import psycopg2
from flask import Blueprint, render_template, request, redirect, url_for, flash
from queries.services_queries import (
    get_all_services,
    get_most_requested_services,
    get_unrequested_services,
    get_above_average_services,
    get_average_service_price,
    get_service_by_id,
    add_service,
    update_service,
    delete_service,
)

services_bp = Blueprint("services", __name__, url_prefix="/services")


def _parse_service_numbers(raw_price, raw_hours):
    """التحقق من السعر (float > 0) وعدد الساعات المقدرة (int >= 1)."""
    try:
        price = float((raw_price or "").strip())
    except ValueError:
        raise ValueError("Please enter a valid numeric price.")

    if price <= 0:
        raise ValueError("Service price must be greater than zero.")

    cleaned_hours = (raw_hours or "").strip()
    if not cleaned_hours.isdigit() or int(cleaned_hours) < 1:
        raise ValueError("Estimated hours must be a positive whole number (e.g., 1, 2, 3).")

    return price, int(cleaned_hours)


def _handle_pg_error(error, context="operation"):
    """تحويل أكواد أخطاء PostgreSQL لرسائل flash واضحة."""
    code = getattr(error, "pgcode", None)
    if code == "23505":
        flash("Service ID already exists. Please use a unique Service ID.", "danger")
    elif code == "23503":
        if context == "delete":
            flash(
                "Cannot delete this service because it is already linked to existing service orders.",
                "danger",
            )
        else:
            flash("Foreign key constraint violation.", "danger")
    elif code == "23514":
        flash("Constraint violation: please ensure price and estimated hours are valid.", "danger")
    elif code == "23502":
        flash("Missing required field. Please fill in all mandatory fields.", "danger")
    else:
        flash(f"Database error during {context}: {error.pgerror or str(error)}", "danger")


@services_bp.route("/", methods=["GET"])
def index():
    search_term = request.args.get("q", "").strip()
    edit_id = request.args.get("edit", "").strip()

    try:
        services = get_all_services(search_term)
        most_requested = get_most_requested_services()
        unrequested = get_unrequested_services()
        above_average = get_above_average_services()
        avg_price = get_average_service_price()
        edit_service = get_service_by_id(edit_id) if edit_id else None

        total_services = len(most_requested)
        above_avg_count = len(above_average)
        unrequested_count = len(unrequested)
    except psycopg2.Error as e:
        _handle_pg_error(e, "loading services data")
        services, most_requested, unrequested, above_average = [], [], [], []
        avg_price = 0.0
        edit_service = None
        total_services = above_avg_count = unrequested_count = 0

    return render_template(
        "services.html",
        active_page="services",
        services=services,
        most_requested=most_requested,
        unrequested=unrequested,
        above_average=above_average,
        avg_price=avg_price,
        edit_service=edit_service,
        search_term=search_term,
        total_services=total_services,
        above_avg_count=above_avg_count,
        unrequested_count=unrequested_count,
    )


@services_bp.route("/add", methods=["POST"])
def add():
    service_id = request.form.get("service_id", "").strip().upper()
    service_name = request.form.get("service_name", "").strip()
    raw_price = request.form.get("price", "")
    raw_hours = request.form.get("est_hours", "")

    if not service_id or not service_name:
        flash("Please fill in Service ID and Service Name.", "warning")
        return redirect(url_for("services.index"))

    try:
        price, est_hours = _parse_service_numbers(raw_price, raw_hours)
        add_service(service_id, service_name, price, est_hours)
        flash(f"Service '{service_name}' ({service_id}) added to catalog successfully.", "success")
    except ValueError as ve:
        flash(str(ve), "warning")
    except psycopg2.Error as e:
        _handle_pg_error(e, "adding service")

    return redirect(url_for("services.index"))


@services_bp.route("/update/<service_id>", methods=["POST"])
def update(service_id):
    service_name = request.form.get("service_name", "").strip()
    raw_price = request.form.get("price", "")
    raw_hours = request.form.get("est_hours", "")

    if not service_name:
        flash("Service Name cannot be empty.", "warning")
        return redirect(url_for("services.index", edit=service_id))

    try:
        price, est_hours = _parse_service_numbers(raw_price, raw_hours)
        rows = update_service(service_id, service_name, price, est_hours)
        if rows:
            flash(f"Service '{service_name}' ({service_id}) updated successfully.", "success")
        else:
            flash(f"Service '{service_id}' not found.", "warning")
    except ValueError as ve:
        flash(str(ve), "warning")
        return redirect(url_for("services.index", edit=service_id))
    except psycopg2.Error as e:
        _handle_pg_error(e, "updating service")
        return redirect(url_for("services.index", edit=service_id))

    return redirect(url_for("services.index"))


@services_bp.route("/delete/<service_id>", methods=["POST"])
def delete(service_id):
    try:
        rows = delete_service(service_id)
        if rows:
            flash(f"Service {service_id} deleted successfully.", "success")
        else:
            flash(f"Service {service_id} not found.", "warning")
    except psycopg2.Error as e:
        _handle_pg_error(e, "delete")

    return redirect(url_for("services.index"))