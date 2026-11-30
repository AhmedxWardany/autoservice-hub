import psycopg2
from flask import Blueprint, render_template, request, redirect, url_for, flash
from queries.inventory_queries import (
    get_spare_parts,
    get_critical_stock_alerts,
    get_parts_usage_and_revenue,
    get_unused_spare_parts,
    restock_spare_part,
    get_parts_dropdown,
)

inventory_bp = Blueprint("inventory", __name__, url_prefix="/inventory")


@inventory_bp.route("/", methods=["GET"])
def index():
    search_name = request.args.get("q", "").strip()
    min_price_raw = request.args.get("min_price", "").strip()
    max_price_raw = request.args.get("max_price", "").strip()
    preset = request.args.get("preset", "").strip()
    restock_part = request.args.get("restock_part", "").strip()

    min_price = None
    max_price = None
    try:
        if min_price_raw:
            min_price = float(min_price_raw)
        if max_price_raw:
            max_price = float(max_price_raw)
    except ValueError:
        flash("من فضلك أدخل أرقام صحيحة في نطاق السعر.", "warning")
        min_price = None
        max_price = None

    parts = []
    critical_alerts = []
    usage_revenue = []
    unused_parts = []
    parts_dropdown = []

    try:
        parts = get_spare_parts(
            search_name=search_name,
            min_price=min_price,
            max_price=max_price,
            preset=preset,
        )
        critical_alerts = get_critical_stock_alerts()
        usage_revenue = get_parts_usage_and_revenue()
        unused_parts = get_unused_spare_parts()
        parts_dropdown = get_parts_dropdown()
    except psycopg2.Error as e:
        flash(f"حصل خطأ أثناء تحميل بيانات المخزون: {e.pgerror or str(e)}", "danger")

    # إحصائيات للـ KPIs (مع تحويل Decimal لـ float)
    out_of_stock_count = sum(1 for a in critical_alerts if a["stock_status"] == "Out of Stock")
    low_stock_only_count = sum(1 for a in critical_alerts if a["stock_status"] == "Low Stock")
    total_parts_revenue = sum(float(u["total_part_revenue"]) for u in usage_revenue)

    return render_template(
        "inventory.html",
        active_page="inventory",
        parts=parts,
        critical_alerts=critical_alerts,
        usage_revenue=usage_revenue,
        unused_parts=unused_parts,
        parts_dropdown=parts_dropdown,
        search_name=search_name,
        min_price_raw=min_price_raw,
        max_price_raw=max_price_raw,
        preset=preset,
        restock_part=restock_part,
        out_of_stock_count=out_of_stock_count,
        low_stock_only_count=low_stock_only_count,
        total_parts_revenue=total_parts_revenue,
    )


@inventory_bp.route("/restock", methods=["POST"])
def restock():
    part_id = request.form.get("part_id", "").strip()
    add_qty_raw = request.form.get("add_qty", "").strip()

    if not part_id or not add_qty_raw:
        flash("من فضلك اختار قطعة الغيار وحدد الكمية المضافة.", "warning")
        return redirect(url_for("inventory.index") + "#restock-form")

    try:
        add_qty = int(add_qty_raw)
        if add_qty <= 0:
            raise ValueError("Quantity must be positive")
    except ValueError:
        flash("الكمية المضافة لازم تكون رقم صحيح موجب.", "warning")
        return redirect(url_for("inventory.index") + "#restock-form")

    try:
        affected = restock_spare_part(part_id=part_id, add_qty=add_qty)
        if affected > 0:
            flash(f"تم تزويد رصيد القطعة {part_id} بعدد (+{add_qty}) بنجاح وتحديث تنبيهات المخزون.", "success")
        else:
            flash(f"لم يتم العثور على قطعة الغيار {part_id}.", "warning")
    except psycopg2.Error as e:
        flash(f"فشل تحديث رصيد المخزون: {e.pgerror or str(e)}", "danger")

    return redirect(url_for("inventory.index"))