from datetime import date
import psycopg2
from flask import Blueprint, render_template, request, redirect, url_for, flash
from queries.payments_queries import (
    get_payments,
    get_revenue_by_payment_method,
    get_unpaid_active_orders,
    get_dual_method_paid_orders,
    create_payment,
    confirm_pending_payment,
    get_service_orders_dropdown,
)

payments_bp = Blueprint("payments", __name__, url_prefix="/payments")


@payments_bp.route("/", methods=["GET"])
def index():
    start_date = request.args.get("start_date", "").strip()
    end_date = request.args.get("end_date", "").strip()
    status_filter = request.args.get("status", "").strip()
    min_col_raw = request.args.get("min_collected", "6000").strip()

    try:
        min_collected = float(min_col_raw) if min_col_raw else 6000.0
    except ValueError:
        min_collected = 6000.0
        flash("قيمة الحد الأدنى للتحصيل غير صالحة، تم استخدام القيمة الافتراضية (6000).", "warning")

    payments = []
    method_stats = []
    unpaid_orders = []
    dual_paid_orders = []
    orders_dropdown = []

    try:
        payments = get_payments(
            start_date=start_date,
            end_date=end_date,
            status_filter=status_filter,
        )
        method_stats = get_revenue_by_payment_method(min_collected=min_collected)
        unpaid_orders = get_unpaid_active_orders()
        dual_paid_orders = get_dual_method_paid_orders()
        orders_dropdown = get_service_orders_dropdown()
    except psycopg2.Error as e:
        flash(f"حصل خطأ أثناء تحميل بيانات المدفوعات: {e.pgerror or str(e)}", "danger")

    # KPIs (مع تحويل Decimal لـ float)
    total_paid_shown = sum(
        float(p["amount"]) for p in payments if p["payment_status"] == "Paid"
    )
    pending_count = sum(1 for p in payments if p["payment_status"] == "Pending")

    return render_template(
        "payments.html",
        active_page="payments",
        payments=payments,
        method_stats=method_stats,
        unpaid_orders=unpaid_orders,
        dual_paid_orders=dual_paid_orders,
        orders_dropdown=orders_dropdown,
        start_date=start_date,
        end_date=end_date,
        status_filter=status_filter,
        min_collected=min_collected,
        total_paid_shown=total_paid_shown,
        pending_count=pending_count,
        today_date=date.today().isoformat(),
    )


@payments_bp.route("/add", methods=["POST"])
def add_payment():
    payment_id = request.form.get("payment_id", "").strip().upper()
    order_id = request.form.get("order_id", "").strip()
    payment_date = request.form.get("payment_date", "").strip()
    amount_raw = request.form.get("amount", "").strip()
    payment_method = request.form.get("payment_method", "").strip()
    payment_status = request.form.get("payment_status", "Paid").strip()

    if not all([payment_id, order_id, payment_date, amount_raw, payment_method, payment_status]):
        flash("من فضلك املى كل الحقول المطلوبة لتسجيل الدفعة.", "warning")
        return redirect(url_for("payments.index") + "#new-payment-form")

    try:
        amount = float(amount_raw)
        if amount <= 0:
            raise ValueError("Amount must be positive")
    except ValueError:
        flash("مبلغ الدفعة لازم يكون رقم موجب صحيح.", "warning")
        return redirect(url_for("payments.index") + "#new-payment-form")

    try:
        create_payment(
            payment_id=payment_id,
            order_id=order_id,
            payment_date=payment_date,
            amount=amount,
            payment_method=payment_method,
            payment_status=payment_status,
        )
        flash(f"تم تسجيل الدفعة {payment_id} بمبلغ EGP {amount:,.2f} بنجاح.", "success")
    except psycopg2.Error as e:
        flash(f"فشل تسجيل الدفعة: {e.pgerror or str(e)}", "danger")

    return redirect(url_for("payments.index"))


@payments_bp.route("/<payment_id>/confirm", methods=["POST"])
def confirm_payment(payment_id):
    try:
        affected = confirm_pending_payment(payment_id=payment_id)
        if affected > 0:
            flash(f"تم تأكيد الدفعة {payment_id} وتحويلها إلى Paid بنجاح.", "success")
        else:
            flash(f"الدفعة {payment_id} غير موجودة أو تم تأكيدها بالفعل.", "warning")
    except psycopg2.Error as e:
        flash(f"فشل تأكيد الدفعة: {e.pgerror or str(e)}", "danger")

    return redirect(url_for("payments.index"))