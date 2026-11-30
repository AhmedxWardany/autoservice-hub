import psycopg2
from flask import Blueprint, render_template, request, redirect, url_for, flash
from queries.appointments_queries import (
    get_appointments_schedule,
    get_appointment_distribution,
    get_appointments_with_orders,
    get_scheduled_only_vehicles,
    cancel_appointment_and_pending_orders,
    get_appointment_by_id,
    add_appointment,
    update_appointment,
    delete_appointment,
    get_branches_dropdown,
    get_vehicles_dropdown,
)

appointments_bp = Blueprint("appointments", __name__, url_prefix="/appointments")


def _handle_pg_error(error, context="operation"):
    """تحويل أكواد أخطاء PostgreSQL لرسائل flash واضحة."""
    code = getattr(error, "pgcode", None)
    if code == "23505":
        flash("Appointment ID already exists. Please use a unique Appointment ID.", "danger")
    elif code == "23503":
        if context == "delete":
            flash(
                "Cannot delete this appointment because it is linked to an existing service order.",
                "danger",
            )
        else:
            flash("Invalid Branch or Vehicle selected.", "danger")
    elif code == "23514":
        flash("Constraint violation: please check that shift and status values are valid.", "danger")
    elif code == "23502":
        flash("Missing required field. Please fill in all mandatory fields.", "danger")
    elif code == "22007":
        flash("Invalid date format provided.", "warning")
    else:
        flash(f"Database error during {context}: {error.pgerror or str(error)}", "danger")


@appointments_bp.route("/", methods=["GET"])
def index():
    start_date = request.args.get("start_date", "").strip()
    end_date = request.args.get("end_date", "").strip()
    search_term = request.args.get("q", "").strip()
    edit_id = request.args.get("edit", "").strip()

    if start_date and end_date and start_date > end_date:
        flash("Start date cannot be after end date.", "warning")
        start_date, end_date = end_date, start_date

    try:
        appointments = get_appointments_schedule(start_date, end_date, search_term)
        distribution = get_appointment_distribution()
        linked_orders = get_appointments_with_orders()
        scheduled_only_vehicles = get_scheduled_only_vehicles()
        branches = get_branches_dropdown()
        vehicles = get_vehicles_dropdown()
        edit_appointment = get_appointment_by_id(edit_id) if edit_id else None

        # حساب KPIs من إجمالي المواعيد (Query 3 فيها كل المواعيد)
        total_appointments = len(linked_orders)
        scheduled_count = sum(1 for row in linked_orders if row["app_status"] == "Scheduled")
        completed_count = sum(1 for row in linked_orders if row["app_status"] == "Completed")
        cancelled_count = sum(1 for row in linked_orders if row["app_status"] == "Cancelled")
    except psycopg2.Error as e:
        _handle_pg_error(e, "loading appointments data")
        appointments, distribution, linked_orders, scheduled_only_vehicles = [], [], [], []
        branches, vehicles, edit_appointment = [], [], None
        total_appointments = scheduled_count = completed_count = cancelled_count = 0

    return render_template(
        "appointments.html",
        active_page="appointments",
        appointments=appointments,
        distribution=distribution,
        linked_orders=linked_orders,
        scheduled_only_vehicles=scheduled_only_vehicles,
        branches=branches,
        vehicles=vehicles,
        edit_appointment=edit_appointment,
        start_date=start_date,
        end_date=end_date,
        search_term=search_term,
        total_appointments=total_appointments,
        scheduled_count=scheduled_count,
        completed_count=completed_count,
        cancelled_count=cancelled_count,
    )


@appointments_bp.route("/add", methods=["POST"])
def add():
    app_id = request.form.get("app_id", "").strip().upper()
    app_date = request.form.get("app_date", "").strip()
    shift = request.form.get("shift", "").strip()
    status = request.form.get("status", "Scheduled").strip()
    branch_id = request.form.get("branch_id", "").strip()
    vehicle_id = request.form.get("vehicle_id", "").strip()

    if not all([app_id, app_date, shift, status, branch_id, vehicle_id]):
        flash("Please fill in all required appointment fields.", "warning")
        return redirect(url_for("appointments.index"))

    try:
        add_appointment(app_id, app_date, shift, status, branch_id, vehicle_id)
        flash(f"Appointment '{app_id}' scheduled successfully.", "success")
    except psycopg2.Error as e:
        _handle_pg_error(e, "adding appointment")

    return redirect(url_for("appointments.index"))


@appointments_bp.route("/update/<app_id>", methods=["POST"])
def update(app_id):
    app_date = request.form.get("app_date", "").strip()
    shift = request.form.get("shift", "").strip()
    status = request.form.get("status", "").strip()
    branch_id = request.form.get("branch_id", "").strip()
    vehicle_id = request.form.get("vehicle_id", "").strip()

    if not all([app_date, shift, status, branch_id, vehicle_id]):
        flash("Please fill in all required fields.", "warning")
        return redirect(url_for("appointments.index", edit=app_id))

    try:
        rows = update_appointment(app_id, app_date, shift, status, branch_id, vehicle_id)
        if rows:
            flash(f"Appointment '{app_id}' updated successfully.", "success")
        else:
            flash(f"Appointment '{app_id}' not found.", "warning")
    except psycopg2.Error as e:
        _handle_pg_error(e, "updating appointment")
        return redirect(url_for("appointments.index", edit=app_id))

    return redirect(url_for("appointments.index"))


@appointments_bp.route("/cancel/<app_id>", methods=["POST"])
def cancel(app_id):
    """تنفيذ Query 5: إلغاء الموعد وتحديث أمر الشغل الـ Pending المرتبط بيه."""
    try:
        updated_apps, updated_orders = cancel_appointment_and_pending_orders(app_id)
        if updated_apps:
            if updated_orders > 0:
                flash(
                    f"Appointment '{app_id}' cancelled and {updated_orders} linked pending service order(s) updated to Cancelled.",
                    "success",
                )
            else:
                flash(
                    f"Appointment '{app_id}' cancelled (no linked pending service orders needed updating).",
                    "info",
                )
        else:
            flash(f"Appointment '{app_id}' not found.", "warning")
    except psycopg2.Error as e:
        _handle_pg_error(e, "cancelling appointment")

    return redirect(url_for("appointments.index"))


@appointments_bp.route("/delete/<app_id>", methods=["POST"])
def delete(app_id):
    try:
        rows = delete_appointment(app_id)
        if rows:
            flash(f"Appointment '{app_id}' deleted successfully.", "success")
        else:
            flash(f"Appointment '{app_id}' not found.", "warning")
    except psycopg2.Error as e:
        _handle_pg_error(e, "delete")

    return redirect(url_for("appointments.index"))