from datetime import datetime
from uuid import uuid4

from sqlalchemy import and_

from models import (
    OperationLog,
    Passenger,
    Station,
    TicketInventory,
    TicketOrder,
    Train,
    TrainStation,
    db,
)


def search_tickets(from_station_id=None, to_station_id=None, travel_date=None):
    query = (
        db.session.query(TicketInventory, Train)
        .join(Train, TicketInventory.train_id == Train.id)
        .filter(Train.status == "enabled")
    )
    if travel_date:
        query = query.filter(TicketInventory.travel_date == travel_date)
    if from_station_id:
        query = query.filter(Train.start_station_id == int(from_station_id))
    if to_station_id:
        query = query.filter(Train.end_station_id == int(to_station_id))
    return query.order_by(Train.depart_time.asc()).all()


def create_order(user_id, inventory_id, passenger_name, id_card, phone):
    inventory = TicketInventory.query.filter(
        and_(TicketInventory.id == inventory_id, TicketInventory.remaining_count > 0)
    ).with_for_update().first()
    if not inventory:
        raise ValueError("余票不足，无法购票。")

    train = Train.query.get(inventory.train_id)
    passenger = Passenger.query.filter_by(user_id=user_id, id_card=id_card).first()
    if not passenger:
        passenger = Passenger(user_id=user_id, name=passenger_name, id_card=id_card, phone=phone)
        db.session.add(passenger)
        db.session.flush()

    inventory.remaining_count -= 1
    order = TicketOrder(
        order_no=f"R{datetime.now().strftime('%Y%m%d%H%M%S')}{uuid4().hex[:8].upper()}",
        user_id=user_id,
        passenger_id=passenger.id,
        train_id=train.id,
        inventory_id=inventory.id,
        travel_date=inventory.travel_date,
        from_station_id=train.start_station_id,
        to_station_id=train.end_station_id,
        seat_type_id=inventory.seat_type_id,
        price=inventory.price,
        status="已支付",
    )
    db.session.add(order)
    db.session.add(OperationLog(user_id=user_id, action="购票", detail=f"订单号：{order.order_no}"))
    db.session.commit()
    return order


def refund_order(user_id, order_id, admin=False):
    query = TicketOrder.query.filter_by(id=order_id)
    if not admin:
        query = query.filter_by(user_id=user_id)
    order = query.first()
    if not order:
        raise ValueError("订单不存在。")
    if order.status != "已支付":
        raise ValueError("只有已支付订单可以退票。")

    inventory = TicketInventory.query.filter_by(id=order.inventory_id).with_for_update().first()
    inventory.remaining_count += 1
    order.status = "已退票"
    db.session.add(OperationLog(user_id=user_id, action="退票", detail=f"订单号：{order.order_no}"))
    db.session.commit()
    return order


def stations_for_select():
    return Station.query.filter_by(status="enabled").order_by(Station.city.asc(), Station.name.asc()).all()


def train_stops(train_id):
    return TrainStation.query.filter_by(train_id=train_id).order_by(TrainStation.sequence_no.asc()).all()
