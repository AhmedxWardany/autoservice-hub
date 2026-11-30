from datetime import date
import psycopg2
from flask import Blueprint, render_template, request, redirect, url_for, flash
from queries.service_orders_queries import (
    get_all_service_orders,
    get_orders_total_cost,
    get_branch_active_revenue,
    get_orders_by_source,
    complete_service_order,
    create_service_order,
    get_vehicles_dropdown,
    get_services_dropdown,
    get_branches_dropdown,
    get_appointments_dropdown,
)

service_orders_bp = Blueprint("service_orders", __name__, url_prefix="/service-orders")


@service_orders_bp.route("/", methods=["GET"])
def index():
    search_note = request.args.get("q", "").strip()
    preset = request.args.get("preset", "").strip()
    min_rev_raw = request.args.get("min_revenue", "5000").strip()

    try:
        min_revenue = float(min_rev_raw) if min_rev_raw else 5000.0
    except ValueError:
        min_revenue = 5000.0
        flash("قيمة الحد الأدنى للإيراد غير صالحة، تم استخدام القيمة الافتراضية (5000).", "warning")

    orders = []
    orders_cost = []
    branch_revenue = []
    orders_source = []
    vehicles = []
    services = []
    branches = []
    appointments = []

    try:
        orders = get_all_service_orders(search_note=search_note, preset=preset)
        orders_cost = get_orders_total_cost()
        branch_revenue = get_branch_active_revenue(min_revenue=min_revenue)
        orders_source = get_orders_by_source()

        vehicles = get_vehicles_dropdown()
        services = get_services_dropdown()
        branches = get_branches_dropdown()
        appointments = get_appointments_dropdown()
    except psycopg2.Error as e:
        flash(f"حصل خطأ أثناء تحميل بيانات أوامر الشغل: {e.pgerror or str(e)}", "danger")

    # إحصائيات سريعة للـ KPI Cards (مع تحويل Decimal لـ float)
    scheduled_count = sum(1 for row in orders_source if row["order_source"] == "Scheduled")
    walkin_count = sum(1 for row in orders_source if row["order_source"] == "Walk-in")
    in_progress_count = sum(1 for row in orders_source if row["status"] == "In Progress")
    grand_total_cost = sum(float(row["total_cost"]) for row in orders_cost)

    return render_template(
        "service_orders.html",
        active_page="service_orders",
        orders=orders,
        orders_cost=orders_cost,
        branch_revenue=branch_revenue,
        orders_source=orders_source,
        vehicles=vehicles,
        services=services,
        branches=branches,
        appointments=appointments,
        search_note=search_note,
        preset=preset,
        min_revenue=min_revenue,
        scheduled_count=scheduled_count,
        walkin_count=walkin_count,
        in_progress_count=in_progress_count,
        grand_total_cost=grand_total_cost,
        today_date=date.today().isoformat(),
    )


@service_orders_bp.route("/add", methods=["POST"])
def add_order():
    order_id = request.form.get("order_id", "").strip().upper()
    vehicle_id = request.form.get("vehicle_id", "").strip()
    service_id = request.form.get("service_id", "").strip()
    branch_id = request.form.get("branch_id", "").strip()
    app_id = request.form.get("app_id", "").strip() or None  # NULL لو Walk-in
    order_date = request.form.get("order_date", "").strip()
    status = request.form.get("status", "Pending").strip()
    notes = request.form.get("notes", "").strip() or None

    if not all([order_id, vehicle_id, service_id, branch_id, order_date, status]):
        flash("من فضلك املى كل الحقول المطلوبة لإضافة أمر الشغل.", "warning")
        return redirect(url_for("service_orders.index") + "#new-order-form")

    try:
        create_service_order(
            order_id=order_id,
            vehicle_id=vehicle_id,
            service_id=service_id,
            branch_id=branch_id,
            app_id=app_id,
            order_date=order_date,
            status=status,
            notes=notes,
        )
        source_label = "Walk-in" if app_id is None else f"Scheduled ({app_id})"
        flash(f"تم إضافة أمر الشغل {order_id} بنجاح ({source_label}).", "success")
    except psycopg2.Error as e:
        flash(f"فشل إضافة أمر الشغل: {e.pgerror or str(e)}", "danger")

    return redirect(url_for("service_orders.index"))


@service_orders_bp.route("/<order_id>/complete", methods=["POST"])
def complete_order(order_id):
    notes = request.form.get("notes", "").strip()
    if not notes:
        notes = "Service checked and completed"

    try:
        affected = complete_service_order(order_id=order_id, notes=notes)
        if affected > 0:
            flash(f"تم إنهاء أمر الشغل {order_id} وتحويله إلى Completed وتحديث الملاحظات.", "success")
        else:
            flash(f"لم يتم العثور على أمر الشغل {order_id}.", "warning")
    except psycopg2.Error as e:
        flash(f"فشل تحديث حالة أمر الشغل: {e.pgerror or str(e)}", "danger")

    return redirect(url_for("service_orders.index"))