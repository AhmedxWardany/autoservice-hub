from flask import Blueprint, render_template, request, redirect, url_for, flash
import psycopg2
from queries.branches_queries import (
    get_branches_staffing_payroll,
    get_branch_collected_revenue,
    get_above_avg_budget_branches,
    get_average_branch_budget,
    get_inactive_branches,
    increase_branch_budget,
    create_branch,
    delete_branch,
)

branches_bp = Blueprint("branches", __name__, url_prefix="/branches")


@branches_bp.route("/", methods=["GET"])
def index():
    search_term = request.args.get("q", "").strip()

    try:
        branches = get_branches_staffing_payroll(search_term if search_term else None)
        revenue_list = get_branch_collected_revenue()
        above_avg_branches = get_above_avg_budget_branches()
        avg_budget = get_average_branch_budget()
        inactive_branches = get_inactive_branches()
    except psycopg2.Error as e:
        flash(f"Database error while loading branches: {e.pgerror or str(e)}", "danger")
        branches = []
        revenue_list = []
        above_avg_branches = []
        avg_budget = 0
        inactive_branches = []

    total_branches = len(branches)
    total_payroll = sum((b["total_monthly_payroll"] or 0) for b in branches)
    total_revenue = sum((r["collected_revenue"] or 0) for r in revenue_list)

    return render_template(
        "branches.html",
        active_page="branches",
        search_term=search_term,
        branches=branches,
        revenue_list=revenue_list,
        above_avg_branches=above_avg_branches,
        avg_budget=avg_budget,
        inactive_branches=inactive_branches,
        total_branches=total_branches,
        total_payroll=total_payroll,
        total_revenue=total_revenue,
    )


@branches_bp.route("/add", methods=["POST"])
def add():
    branch_id = request.form.get("branch_id", "").strip().upper()
    branch_name = request.form.get("branch_name", "").strip()
    city = request.form.get("city", "").strip()
    budget_raw = request.form.get("budget", "").strip()

    if not branch_id or not branch_name or not city or not budget_raw:
        flash("Please fill in all required fields to add a branch.", "warning")
        return redirect(url_for("branches.index"))

    try:
        budget = float(budget_raw)
        if budget < 0:
            flash("Budget must be a positive number.", "warning")
            return redirect(url_for("branches.index"))

        create_branch(branch_id, branch_name, city, budget)
        flash(f"Branch '{branch_name}' ({branch_id}) added successfully.", "success")
    except ValueError:
        flash("Invalid budget value. Please enter a valid number.", "danger")
    except psycopg2.errors.UniqueViolation:
        flash(f"Branch ID '{branch_id}' already exists. Please use a unique ID.", "danger")
    except psycopg2.errors.CheckViolation:
        flash("Branch data violates database constraints (check budget value).", "danger")
    except psycopg2.Error as e:
        flash(f"Database error: {e.pgerror or str(e)}", "danger")

    return redirect(url_for("branches.index"))


@branches_bp.route("/increase-budget", methods=["POST"])
def update_budget():
    branch_id = request.form.get("branch_id", "").strip()
    amount_raw = request.form.get("amount", "").strip()

    if not branch_id or not amount_raw:
        flash("Please select a branch and enter an amount.", "warning")
        return redirect(url_for("branches.index"))

    try:
        amount = float(amount_raw)
        if amount == 0:
            flash("Amount cannot be zero.", "warning")
            return redirect(url_for("branches.index"))

        affected = increase_branch_budget(branch_id, amount)
        if affected > 0:
            flash(f"Budget for branch {branch_id} updated by {amount:,.2f} EGP.", "success")
        else:
            flash(f"Branch {branch_id} was not found.", "warning")
    except ValueError:
        flash("Invalid amount. Please enter a valid number.", "danger")
    except psycopg2.errors.CheckViolation:
        flash("Budget update rejected: resulting budget violates database constraints.", "danger")
    except psycopg2.Error as e:
        flash(f"Database error: {e.pgerror or str(e)}", "danger")

    return redirect(url_for("branches.index"))


@branches_bp.route("/delete/<branch_id>", methods=["POST"])
def remove(branch_id):
    try:
        affected = delete_branch(branch_id)
        if affected > 0:
            flash(f"Branch {branch_id} deleted successfully.", "success")
        else:
            flash(f"Branch {branch_id} not found.", "warning")
    except psycopg2.errors.ForeignKeyViolation:
        flash(
            f"Cannot delete branch {branch_id}: it is still referenced by mechanics, customers, or service orders.",
            "danger",
        )
    except psycopg2.Error as e:
        flash(f"Database error: {e.pgerror or str(e)}", "danger")

    return redirect(url_for("branches.index"))