from datetime import datetime

from flask import Blueprint, flash, redirect, render_template, request, url_for

from models import SeatType, Station, TicketInventory, TicketOrder, Train, TrainStation, User, db
from services.admin_service import dashboard_stats, inventory_rows
from services.ticket_service import refund_order
from utils.auth import admin_required, current_admin


admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


def parse_time(value):
    return datetime.strptime(value, "%H:%M").time() if value else None


@admin_bp.route("/")
@admin_required
def dashboard():
    return render_template("admin/dashboard.html", stats=dashboard_stats())


@admin_bp.route("/users")
@admin_required
def users():
    return render_template("admin/users.html", users=User.query.order_by(User.id.asc()).all())


@admin_bp.route("/users/<int:user_id>/toggle", methods=["POST"])
@admin_required
def user_toggle(user_id):
    user = User.query.get_or_404(user_id)
    if user.role == "admin":
        flash("管理员账号不能禁用。", "warning")
    else:
        user.status = "disabled" if user.status == "normal" else "normal"
        db.session.commit()
        flash("用户状态已更新。", "success")
    return redirect(url_for("admin.users"))


@admin_bp.route("/stations", methods=["GET", "POST"])
@admin_required
def stations():
    if request.method == "POST":
        station_id = request.form.get("id")
        station = Station.query.get(station_id) if station_id else Station()
        station.name = request.form.get("name", "").strip()
        station.city = request.form.get("city", "").strip()
        station.status = request.form.get("status", "enabled")
        db.session.add(station)
        db.session.commit()
        flash("车站信息已保存。", "success")
        return redirect(url_for("admin.stations"))
    return render_template("admin/stations.html", stations=Station.query.order_by(Station.id.asc()).all())


@admin_bp.route("/stations/<int:station_id>/delete", methods=["POST"])
@admin_required
def station_delete(station_id):
    db.session.delete(Station.query.get_or_404(station_id))
    db.session.commit()
    flash("车站已删除。", "success")
    return redirect(url_for("admin.stations"))


@admin_bp.route("/trains", methods=["GET", "POST"])
@admin_required
def trains():
    if request.method == "POST":
        train_id = request.form.get("id")
        train = Train.query.get(train_id) if train_id else Train()
        train.train_no = request.form.get("train_no", "").strip()
        train.train_type = request.form.get("train_type", "高铁")
        train.start_station_id = int(request.form.get("start_station_id"))
        train.end_station_id = int(request.form.get("end_station_id"))
        train.depart_time = parse_time(request.form.get("depart_time"))
        train.arrive_time = parse_time(request.form.get("arrive_time"))
        train.duration = request.form.get("duration", "").strip()
        train.status = request.form.get("status", "enabled")
        db.session.add(train)
        db.session.commit()
        flash("车次信息已保存。", "success")
        return redirect(url_for("admin.trains"))
    return render_template("admin/trains.html", trains=Train.query.order_by(Train.id.asc()).all(), stations=Station.query.all())


@admin_bp.route("/trains/<int:train_id>/delete", methods=["POST"])
@admin_required
def train_delete(train_id):
    db.session.delete(Train.query.get_or_404(train_id))
    db.session.commit()
    flash("车次已删除。", "success")
    return redirect(url_for("admin.trains"))


@admin_bp.route("/stops", methods=["GET", "POST"])
@admin_required
def stops():
    if request.method == "POST":
        stop_id = request.form.get("id")
        stop = TrainStation.query.get(stop_id) if stop_id else TrainStation()
        stop.train_id = int(request.form.get("train_id"))
        stop.station_id = int(request.form.get("station_id"))
        stop.sequence_no = int(request.form.get("sequence_no"))
        stop.arrive_time = parse_time(request.form.get("arrive_time"))
        stop.depart_time = parse_time(request.form.get("depart_time"))
        stop.stop_minutes = int(request.form.get("stop_minutes") or 0)
        db.session.add(stop)
        db.session.commit()
        flash("经停站信息已保存。", "success")
        return redirect(url_for("admin.stops"))
    return render_template("admin/stops.html", stops=TrainStation.query.order_by(TrainStation.train_id.asc(), TrainStation.sequence_no.asc()).all(), trains=Train.query.all(), stations=Station.query.all())


@admin_bp.route("/stops/<int:stop_id>/delete", methods=["POST"])
@admin_required
def stop_delete(stop_id):
    db.session.delete(TrainStation.query.get_or_404(stop_id))
    db.session.commit()
    flash("经停站已删除。", "success")
    return redirect(url_for("admin.stops"))


@admin_bp.route("/seats", methods=["GET", "POST"])
@admin_required
def seats():
    if request.method == "POST":
        seat_id = request.form.get("id")
        seat = SeatType.query.get(seat_id) if seat_id else SeatType()
        seat.name = request.form.get("name", "").strip()
        seat.description = request.form.get("description", "").strip()
        db.session.add(seat)
        db.session.commit()
        flash("座位类型已保存。", "success")
        return redirect(url_for("admin.seats"))
    return render_template("admin/seats.html", seats=SeatType.query.order_by(SeatType.id.asc()).all())


@admin_bp.route("/inventory", methods=["GET", "POST"])
@admin_required
def inventory():
    if request.method == "POST":
        item_id = request.form.get("id")
        item = TicketInventory.query.get(item_id) if item_id else TicketInventory()
        item.train_id = int(request.form.get("train_id"))
        item.seat_type_id = int(request.form.get("seat_type_id"))
        item.travel_date = datetime.strptime(request.form.get("travel_date"), "%Y-%m-%d").date()
        item.price = request.form.get("price")
        item.total_count = int(request.form.get("total_count") or 0)
        item.remaining_count = int(request.form.get("remaining_count") or 0)
        db.session.add(item)
        db.session.commit()
        flash("库存信息已保存。", "success")
        return redirect(url_for("admin.inventory"))
    return render_template("admin/inventory.html", inventory=inventory_rows(), trains=Train.query.all(), seats=SeatType.query.all())


@admin_bp.route("/orders")
@admin_required
def orders():
    status = request.args.get("status", "")
    query = TicketOrder.query
    if status:
        query = query.filter_by(status=status)
    return render_template("admin/orders.html", orders=query.order_by(TicketOrder.created_at.desc()).all(), status=status)


@admin_bp.route("/orders/<int:order_id>/refund", methods=["POST"])
@admin_required
def order_refund(order_id):
    try:
        refund_order(current_admin().id, order_id, admin=True)
        flash("管理员退票处理成功。", "success")
    except ValueError as exc:
        db.session.rollback()
        flash(str(exc), "danger")
    return redirect(url_for("admin.orders"))


@admin_bp.route("/stats")
@admin_required
def stats():
    rows = (
        db.session.query(Train.train_no, db.func.count(TicketOrder.id), db.func.coalesce(db.func.sum(TicketOrder.price), 0))
        .join(TicketOrder, TicketOrder.train_id == Train.id)
        .group_by(Train.train_no)
        .all()
    )
    return render_template("admin/stats.html", rows=rows, stats=dashboard_stats())
