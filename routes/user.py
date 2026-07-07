from datetime import date

from flask import Blueprint, flash, redirect, render_template, request, url_for

from models import Passenger, TicketInventory, TicketOrder, Train, db
from services.ticket_service import create_order, refund_order, search_tickets, stations_for_select, train_stops
from utils.auth import current_user, login_required, user_session_url_args


user_bp = Blueprint("user", __name__)


@user_bp.route("/")
def root():
    return redirect(url_for("auth.login"))


@user_bp.route("/user")
@login_required
def index():
    return render_template("user/index.html", user=current_user())


@user_bp.route("/user/profile", methods=["GET", "POST"])
@login_required
def profile():
    user = current_user()
    if request.method == "POST":
        user.real_name = request.form.get("real_name", "").strip()
        user.phone = request.form.get("phone", "").strip()
        user.id_card = request.form.get("id_card", "").strip()
        db.session.commit()
        flash("个人信息已更新。", "success")
        return redirect(url_for("user.profile", **user_session_url_args()))
    return render_template("user/profile.html", user=user)


@user_bp.route("/tickets")
@login_required
def tickets():
    travel_date = request.args.get("travel_date") or date.today().isoformat()
    rows = search_tickets(
        from_station_id=request.args.get("from_station_id"),
        to_station_id=request.args.get("to_station_id"),
        travel_date=travel_date,
    )
    return render_template(
        "user/tickets.html",
        rows=rows,
        stations=stations_for_select(),
        query=request.args,
        travel_date=travel_date,
    )


@user_bp.route("/tickets/<int:inventory_id>")
@login_required
def ticket_detail(inventory_id):
    inventory = TicketInventory.query.get_or_404(inventory_id)
    train = Train.query.get_or_404(inventory.train_id)
    return render_template("user/ticket_detail.html", inventory=inventory, train=train, stops=train_stops(train.id))


@user_bp.route("/orders/create/<int:inventory_id>", methods=["GET", "POST"])
@login_required
def order_create(inventory_id):
    user = current_user()
    inventory = TicketInventory.query.get_or_404(inventory_id)
    if request.method == "POST":
        try:
            create_order(
                user_id=user.id,
                inventory_id=inventory_id,
                passenger_name=request.form.get("passenger_name", "").strip(),
                id_card=request.form.get("id_card", "").strip(),
                phone=request.form.get("phone", "").strip(),
            )
            flash("购票成功。", "success")
            return redirect(url_for("user.orders", **user_session_url_args()))
        except ValueError as exc:
            db.session.rollback()
            flash(str(exc), "danger")
    passenger = Passenger.query.filter_by(user_id=user.id).first()
    return render_template("user/order_confirm.html", inventory=inventory, passenger=passenger)


@user_bp.route("/orders")
@login_required
def orders():
    user = current_user()
    rows = TicketOrder.query.filter_by(user_id=user.id).order_by(TicketOrder.created_at.desc()).all()
    return render_template("user/orders.html", orders=rows)


@user_bp.route("/orders/<int:order_id>")
@login_required
def order_detail(order_id):
    user = current_user()
    order = TicketOrder.query.filter_by(id=order_id, user_id=user.id).first_or_404()
    return render_template("user/order_detail.html", order=order, stops=train_stops(order.train_id))


@user_bp.route("/orders/<int:order_id>/refund", methods=["POST"])
@login_required
def order_refund(order_id):
    user = current_user()
    try:
        refund_order(user.id, order_id)
        flash("退票成功。", "success")
    except ValueError as exc:
        db.session.rollback()
        flash(str(exc), "danger")
    return redirect(url_for("user.orders", **user_session_url_args()))
