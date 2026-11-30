from flask import Blueprint, render_template, request, redirect, url_for, flash
from queries.reports_queries import (
    get_branch_scorecard,
    get_mechanic_productivity,
    get_vip_customers,
    get_avg_paid_payment,
    get_customer_activity_audit,
    get_unlinked_cancelled_appointments,
    delete_unlinked_cancelled_appointment,
)

reports_bp = Blueprint("reports", __name__, url_prefix="/reports")


@reports_bp.route("/", methods=["GET"])
def index():
    activity_filter = request.args.get("activity", "all").strip().lower()

    branch_scorecard = []
    mechanic_productivity = []
    vip_customers = []
    customer_audit = []
    unlinked_cancelled = []
    avg_paid_amount = 0.0

    try:
        raw_branches = get_branch_scorecard()
        for row in raw_branches:
            item = dict(row)
            item["budget"] = float(item.get("budget") or 0)
            item["total_paid_revenue"] = float(item.get("total_paid_revenue") or 0)
            branch_scorecard.append(item)

        raw_mechanics = get_mechanic_productivity()
        for row in raw_mechanics:
            item = dict(row)
            item["total_hours_worked"] = float(item.get("total_hours_worked") or 0)
            mechanic_productivity.append(item)

        raw_vips = get_vip_customers()
        for row in raw_vips:
            item = dict(row)
            item["total_spent"] = float(item.get("total_spent") or 0)
            vip_customers.append(item)

        avg_row = get_avg_paid_payment()
        avg_paid_amount = float(avg_row["avg_amount"]) if avg_row else 0.0

        all_customer_audit = get_customer_activity_audit()
        unlinked_cancelled = get_unlinked_cancelled_appointments()
    except Exception as e:
        flash(f"Failed to load analytics data: {e}", "danger")
        all_customer_audit = []

    # Counts for KPIs & Filter Badges
    active_count = sum(
        1 for c in all_customer_audit if c["activity_status"] == "Active Customer"
    )
    inactive_count = sum(
        1 for c in all_customer_audit if c["activity_status"] != "Active Customer"
    )

    # Apply Customer Activity Filter
    if activity_filter == "active":
        customer_audit = [
            c for c in all_customer_audit if c["activity_status"] == "Active Customer"
        ]
    elif activity_filter == "inactive":
        customer_audit = [
            c for c in all_customer_audit if c["activity_status"] != "Active Customer"
        ]
    else:
        activity_filter = "all"
        customer_audit = all_customer_audit

    # Summary KPIs
    total_revenue = sum(b["total_paid_revenue"] for b in branch_scorecard)
    total_completed_orders = sum(int(b.get("completed_orders") or 0) for b in branch_scorecard)

    # Chart.js Payloads (Pure JSON-safe floats)
    branch_chart_data = {
        "labels": [b["branch_name"] for b in branch_scorecard],
        "revenues": [b["total_paid_revenue"] for b in branch_scorecard],
    }

    mechanic_chart_data = {
        "labels": [m["mechanic_name"] for m in mechanic_productivity],
        "hours": [m["total_hours_worked"] for m in mechanic_productivity],
    }

    return render_template(
        "reports.html",
        active_page="reports",
        branch_scorecard=branch_scorecard,
        mechanic_productivity=mechanic_productivity,
        vip_customers=vip_customers,
        avg_paid_amount=avg_paid_amount,
        customer_audit=customer_audit,
        activity_filter=activity_filter,
        active_count=active_count,
        inactive_count=inactive_count,
        total_customers_audit=len(all_customer_audit),
        unlinked_cancelled=unlinked_cancelled,
        total_revenue=total_revenue,
        total_completed_orders=total_completed_orders,
        branch_chart_data=branch_chart_data,
        mechanic_chart_data=mechanic_chart_data,
    )


@reports_bp.route("/cleanup/<app_id>", methods=["POST"])
def cleanup_appointment(app_id):
    try:
        affected = delete_unlinked_cancelled_appointment(app_id)
        if affected > 0:
            flash(
                f"Appointment {app_id} was safely deleted (unlinked & cancelled).",
                "success",
            )
        else:
            flash(
                f"Skipped {app_id}: either it is linked to a service order, not cancelled, or already removed.",
                "warning",
            )
    except Exception as e:
        flash(f"Error deleting appointment {app_id}: {e}", "danger")

    return redirect(url_for("reports.index") + "#db-cleanup")