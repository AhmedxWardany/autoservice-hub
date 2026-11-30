import psycopg2
from flask import Blueprint, render_template, request, redirect, url_for, flash
from queries.mechanics_queries import (
    get_mechanics_with_supervisors,
    get_mechanic_workload,
    get_trainee_mechanics,
    get_specialty_salary_stats,
    assign_trainee_salary,
    get_mechanic_by_id,
    add_mechanic,
    update_mechanic,
    delete_mechanic,
    get_branches_dropdown,
    get_supervisors_dropdown,
)

mechanics_bp = Blueprint("mechanics", __name__, url_prefix="/mechanics")


def _parse_optional_salary(raw_value):
    """تحويل الراتب لـ float أو None لو الحقل فاضي (متدرب)."""
    cleaned = (raw_value or "").strip()
    if not cleaned:
        return None
    salary = float(cleaned)
    if salary < 0:
        raise ValueError("Salary cannot be negative.")
    return salary


def _handle_pg_error(error, context="operation"):
    """تحويل أكواد أخطاء PostgreSQL لرسائل flash واضحة."""
    code = getattr(error, "pgcode", None)
    if code == "23505":
        flash("Mechanic ID already exists. Please use a unique Mechanic ID.", "danger")
    elif code == "23503":
        if context == "delete":
            flash(
                "Cannot delete this mechanic because they are assigned to service orders or supervise other mechanics.",
                "danger",
            )
        else:
            flash("Invalid Branch or Supervisor selected.", "danger")
    elif code == "23514":
        flash("Constraint violation: please check that salary and values are valid.", "danger")
    elif code == "23502":
        flash("Missing required field. Please fill in all mandatory fields.", "danger")
    else:
        flash(f"Database error during {context}: {error.pgerror or str(error)}", "danger")


@mechanics_bp.route("/", methods=["GET"])
def index():
    search_term = request.args.get("q", "").strip()
    edit_id = request.args.get("edit", "").strip()

    try:
        mechanics = get_mechanics_with_supervisors(search_term)
        workload = get_mechanic_workload()
        trainees = get_trainee_mechanics()
        specialty_stats = get_specialty_salary_stats()
        branches = get_branches_dropdown()
        supervisors = get_supervisors_dropdown()
        edit_mechanic = get_mechanic_by_id(edit_id) if edit_id else None

        # حساب KPIs سريعة من البيانات الموجودة
        total_mechanics = len(workload)
        trainees_count = len(trainees)
        salaried_count = total_mechanics - trainees_count
        total_hours = sum(float(row["total_hours_worked"] or 0) for row in workload)
    except psycopg2.Error as e:
        _handle_pg_error(e, "loading mechanics data")
        mechanics, workload, trainees, specialty_stats = [], [], [], []
        branches, supervisors, edit_mechanic = [], [], None
        total_mechanics = salaried_count = trainees_count = 0
        total_hours = 0

    return render_template(
        "mechanics.html",
        active_page="mechanics",
        mechanics=mechanics,
        workload=workload,
        trainees=trainees,
        specialty_stats=specialty_stats,
        branches=branches,
        supervisors=supervisors,
        edit_mechanic=edit_mechanic,
        search_term=search_term,
        total_mechanics=total_mechanics,
        salaried_count=salaried_count,
        trainees_count=trainees_count,
        total_hours=total_hours,
    )


@mechanics_bp.route("/add", methods=["POST"])
def add():
    mech_id = request.form.get("mech_id", "").strip().upper()
    name = request.form.get("name", "").strip()
    specialty = request.form.get("specialty", "").strip()
    hire_date = request.form.get("hire_date", "").strip()
    branch_id = request.form.get("branch_id", "").strip()
    supervisor_id = request.form.get("supervisor_id", "").strip() or None

    if not all([mech_id, name, specialty, hire_date, branch_id]):
        flash("Please fill in all required fields (ID, Name, Specialty, Hire Date, Branch).", "warning")
        return redirect(url_for("mechanics.index"))

    if supervisor_id == mech_id:
        flash("A mechanic cannot be their own supervisor.", "warning")
        return redirect(url_for("mechanics.index"))

    try:
        salary = _parse_optional_salary(request.form.get("salary"))
        add_mechanic(mech_id, name, specialty, hire_date, salary, branch_id, supervisor_id)
        flash(f"Mechanic '{name}' ({mech_id}) added successfully.", "success")
    except ValueError as ve:
        flash(str(ve), "warning")
    except psycopg2.Error as e:
        _handle_pg_error(e, "adding mechanic")

    return redirect(url_for("mechanics.index"))


@mechanics_bp.route("/update/<mech_id>", methods=["POST"])
def update(mech_id):
    name = request.form.get("name", "").strip()
    specialty = request.form.get("specialty", "").strip()
    hire_date = request.form.get("hire_date", "").strip()
    branch_id = request.form.get("branch_id", "").strip()
    supervisor_id = request.form.get("supervisor_id", "").strip() or None

    if not all([name, specialty, hire_date, branch_id]):
        flash("Please fill in all required fields.", "warning")
        return redirect(url_for("mechanics.index", edit=mech_id))

    if supervisor_id == mech_id:
        flash("A mechanic cannot be their own supervisor.", "warning")
        return redirect(url_for("mechanics.index", edit=mech_id))

    try:
        salary = _parse_optional_salary(request.form.get("salary"))
        rows = update_mechanic(mech_id, name, specialty, hire_date, salary, branch_id, supervisor_id)
        if rows:
            flash(f"Mechanic '{name}' ({mech_id}) updated successfully.", "success")
        else:
            flash(f"Mechanic '{mech_id}' was not found.", "warning")
    except ValueError as ve:
        flash(str(ve), "warning")
        return redirect(url_for("mechanics.index", edit=mech_id))
    except psycopg2.Error as e:
        _handle_pg_error(e, "updating mechanic")
        return redirect(url_for("mechanics.index", edit=mech_id))

    return redirect(url_for("mechanics.index"))


@mechanics_bp.route("/assign-salary/<mech_id>", methods=["POST"])
def assign_salary(mech_id):
    """تنفيذ Query 5: تعيين راتب لفني متدرب بعد انتهاء فترة التدريب."""
    raw_salary = request.form.get("salary", "").strip()
    try:
        salary = float(raw_salary)
        if salary <= 0:
            raise ValueError("Assigned salary must be greater than zero.")
        rows = assign_trainee_salary(mech_id, salary)
        if rows:
            flash(f"Salary ({salary:,.2f} EGP) assigned to mechanic {mech_id} successfully.", "success")
        else:
            flash(f"Mechanic {mech_id} not found.", "warning")
    except ValueError as ve:
        flash(str(ve) if raw_salary else "Please enter a valid salary amount.", "warning")
    except psycopg2.Error as e:
        _handle_pg_error(e, "assigning salary")

    return redirect(url_for("mechanics.index"))


@mechanics_bp.route("/delete/<mech_id>", methods=["POST"])
def delete(mech_id):
    try:
        rows = delete_mechanic(mech_id)
        if rows:
            flash(f"Mechanic {mech_id} deleted successfully.", "success")
        else:
            flash(f"Mechanic {mech_id} not found.", "warning")
    except psycopg2.Error as e:
        _handle_pg_error(e, "delete")

    return redirect(url_for("mechanics.index"))