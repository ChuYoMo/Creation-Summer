from datetime import date, time
from decimal import Decimal
from random import SystemRandom

from models import Passenger, SeatType, Station, TicketInventory, TicketOrder, Train, TrainStation, User, db


DEMO_TRAIN_NOS = ("G101", "D305")
DEMO_BASE_PRICES = {
    ("G101", "二等座"): Decimal("553.00"),
    ("G101", "一等座"): Decimal("933.00"),
    ("G101", "商务座"): Decimal("1748.00"),
    ("D305", "二等座"): Decimal("117.00"),
    ("D305", "一等座"): Decimal("188.00"),
}
RANDOM = SystemRandom()


def expire_outdated_data(today=None):
    today = today or date.today()
    expired_orders = TicketOrder.query.filter(
        TicketOrder.travel_date < today,
        TicketOrder.status == "已支付",
    ).all()
    expired_inventories = TicketInventory.query.filter(TicketInventory.travel_date < today).all()

    changed = False
    for order in expired_orders:
        order.status = "已过期"
        changed = True
    for inventory in expired_inventories:
        if inventory.remaining_count != 0:
            inventory.remaining_count = 0
            changed = True
    return changed


def paid_order_count(inventory_id):
    return TicketOrder.query.filter_by(inventory_id=inventory_id, status="已支付").count()


def varied_price(inventory):
    base = DEMO_BASE_PRICES.get(
        (inventory.train.train_no, inventory.seat_type.name),
        Decimal(inventory.price),
    )
    rate = Decimal(RANDOM.choice(["0.96", "0.98", "1.00", "1.02", "1.05"]))
    return (base * rate).quantize(Decimal("0.01"))


def refresh_demo_inventory_dates():
    today = date.today()
    demo_inventories = (
        TicketInventory.query.join(Train)
        .filter(Train.train_no.in_(DEMO_TRAIN_NOS))
        .all()
    )
    changed = False
    for inventory in demo_inventories:
        duplicate = (
            TicketInventory.query.filter_by(
                train_id=inventory.train_id,
                seat_type_id=inventory.seat_type_id,
                travel_date=today,
            )
            .filter(TicketInventory.id != inventory.id)
            .first()
        )
        if duplicate:
            if inventory.remaining_count != 0:
                inventory.remaining_count = 0
                changed = True
            continue

        if inventory.travel_date != today:
            inventory.travel_date = today
            changed = True

        max_remaining = max(inventory.total_count - paid_order_count(inventory.id), 0)
        if max_remaining > 0:
            next_remaining = RANDOM.randint(max(1, max_remaining // 5), max_remaining)
        else:
            next_remaining = 0
        if inventory.remaining_count != next_remaining:
            inventory.remaining_count = next_remaining
            changed = True

        next_price = varied_price(inventory)
        if inventory.price != next_price:
            inventory.price = next_price
            changed = True

    if changed:
        db.session.commit()


def maintain_runtime_data():
    changed = expire_outdated_data()
    refresh_demo_inventory_dates()
    if changed:
        db.session.commit()


def seed_data():
    if User.query.first():
        maintain_runtime_data()
        return

    admin = User(username="admin", real_name="系统管理员", phone="13800000000", role="admin")
    admin.set_password("admin123")
    user = User(username="user", real_name="张三", phone="13900000000", id_card="110101200001010011")
    user.set_password("user123")
    db.session.add_all([admin, user])

    beijing = Station(name="北京南", city="北京")
    shanghai = Station(name="上海虹桥", city="上海")
    nanjing = Station(name="南京南", city="南京")
    hangzhou = Station(name="杭州东", city="杭州")
    db.session.add_all([beijing, shanghai, nanjing, hangzhou])
    db.session.flush()

    second = SeatType(name="二等座", description="普通二等座")
    first = SeatType(name="一等座", description="舒适一等座")
    business = SeatType(name="商务座", description="商务座")
    db.session.add_all([second, first, business])
    db.session.flush()

    train1 = Train(
        train_no="G101",
        train_type="高铁",
        start_station_id=beijing.id,
        end_station_id=shanghai.id,
        depart_time=time(8, 0),
        arrive_time=time(13, 28),
        duration="5小时28分",
    )
    train2 = Train(
        train_no="D305",
        train_type="动车",
        start_station_id=nanjing.id,
        end_station_id=hangzhou.id,
        depart_time=time(9, 30),
        arrive_time=time(11, 45),
        duration="2小时15分",
    )
    db.session.add_all([train1, train2])
    db.session.flush()

    db.session.add_all(
        [
            TrainStation(train_id=train1.id, station_id=beijing.id, sequence_no=1, depart_time=time(8, 0)),
            TrainStation(train_id=train1.id, station_id=nanjing.id, sequence_no=2, arrive_time=time(11, 20), depart_time=time(11, 26), stop_minutes=6),
            TrainStation(train_id=train1.id, station_id=shanghai.id, sequence_no=3, arrive_time=time(13, 28)),
            TrainStation(train_id=train2.id, station_id=nanjing.id, sequence_no=1, depart_time=time(9, 30)),
            TrainStation(train_id=train2.id, station_id=hangzhou.id, sequence_no=2, arrive_time=time(11, 45)),
        ]
    )

    db.session.add_all(
        [
            TicketInventory(train_id=train1.id, seat_type_id=second.id, travel_date=date.today(), price=553, total_count=120, remaining_count=96),
            TicketInventory(train_id=train1.id, seat_type_id=first.id, travel_date=date.today(), price=933, total_count=60, remaining_count=38),
            TicketInventory(train_id=train1.id, seat_type_id=business.id, travel_date=date.today(), price=1748, total_count=20, remaining_count=8),
            TicketInventory(train_id=train2.id, seat_type_id=second.id, travel_date=date.today(), price=117, total_count=100, remaining_count=76),
            TicketInventory(train_id=train2.id, seat_type_id=first.id, travel_date=date.today(), price=188, total_count=50, remaining_count=19),
        ]
    )

    db.session.flush()
    db.session.add(Passenger(user_id=user.id, name="张三", id_card="110101200001010011", phone="13900000000"))
    db.session.commit()
    maintain_runtime_data()
