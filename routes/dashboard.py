from flask import Blueprint, render_template
from queries.dashboard_queries import (
    get_revenue_kpi,
    get_orders_by_status,
    get_low_stock_parts,
    get_operational_kpis,
    get_recent_service_orders,
)

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/")
def index():
    revenue_data = get_revenue_kpi()
    ops_kpis = get_operational_kpis()
    low_stock_parts = get_low_stock_parts()
    recent_orders = get_recent_service_orders(limit=6)
    status_rows = get_orders_by_status()

    # تجهيز بيانات الرسم البياني بالترتيب الثابت للحالات
    status_map = {row["status"]: row["orders_count"] for row in status_rows}
    chart_labels = ["Completed", "In Progress", "Pending", "Cancelled"]
    chart_values = [status_map.get(label, 0) for label in chart_labels]

    return render_template(
        "dashboard.html",
        active_page="dashboard",
        total_revenue=revenue_data["total_revenue"] if revenue_data else 0,
        paid_transactions=revenue_data["total_paid_transactions"] if revenue_data else 0,
        active_orders=ops_kpis["active_orders"],
        in_progress_orders=ops_kpis["in_progress_orders"],
        low_stock_count=len(low_stock_parts),
        scheduled_appointments=ops_kpis["scheduled_appointments"],
        low_stock_parts=low_stock_parts,
        recent_orders=recent_orders,
        chart_labels=chart_labels,
        chart_values=chart_values,
    )