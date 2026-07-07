from datetime import datetime

from werkzeug.security import check_password_hash, generate_password_hash

from . import db


class User(db.Model):
    __tablename__ = "user"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    real_name = db.Column(db.String(50), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    id_card = db.Column(db.String(30), nullable=True)
    role = db.Column(db.String(20), nullable=False, default="user")
    status = db.Column(db.String(20), nullable=False, default="normal")
    created_at = db.Column(db.DateTime, default=datetime.now)

    passengers = db.relationship("Passenger", backref="user", lazy=True)
    orders = db.relationship("TicketOrder", backref="user", lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class Station(db.Model):
    __tablename__ = "station"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), unique=True, nullable=False)
    city = db.Column(db.String(80), nullable=False)
    status = db.Column(db.String(20), nullable=False, default="enabled")


class Train(db.Model):
    __tablename__ = "train"

    id = db.Column(db.Integer, primary_key=True)
    train_no = db.Column(db.String(30), unique=True, nullable=False)
    train_type = db.Column(db.String(20), nullable=False, default="高铁")
    start_station_id = db.Column(db.Integer, db.ForeignKey("station.id"), nullable=False)
    end_station_id = db.Column(db.Integer, db.ForeignKey("station.id"), nullable=False)
    depart_time = db.Column(db.Time, nullable=False)
    arrive_time = db.Column(db.Time, nullable=False)
    duration = db.Column(db.String(30), nullable=False)
    status = db.Column(db.String(20), nullable=False, default="enabled")

    start_station = db.relationship("Station", foreign_keys=[start_station_id])
    end_station = db.relationship("Station", foreign_keys=[end_station_id])
    stops = db.relationship("TrainStation", backref="train", cascade="all, delete-orphan")
    inventories = db.relationship("TicketInventory", backref="train", cascade="all, delete-orphan")


class TrainStation(db.Model):
    __tablename__ = "train_station"

    id = db.Column(db.Integer, primary_key=True)
    train_id = db.Column(db.Integer, db.ForeignKey("train.id"), nullable=False)
    station_id = db.Column(db.Integer, db.ForeignKey("station.id"), nullable=False)
    sequence_no = db.Column(db.Integer, nullable=False)
    arrive_time = db.Column(db.Time, nullable=True)
    depart_time = db.Column(db.Time, nullable=True)
    stop_minutes = db.Column(db.Integer, nullable=False, default=0)

    station = db.relationship("Station")


class SeatType(db.Model):
    __tablename__ = "seat_type"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)
    description = db.Column(db.String(200), nullable=True)


class TicketInventory(db.Model):
    __tablename__ = "ticket_inventory"

    id = db.Column(db.Integer, primary_key=True)
    train_id = db.Column(db.Integer, db.ForeignKey("train.id"), nullable=False)
    seat_type_id = db.Column(db.Integer, db.ForeignKey("seat_type.id"), nullable=False)
    travel_date = db.Column(db.Date, nullable=False)
    price = db.Column(db.Numeric(10, 2), nullable=False)
    total_count = db.Column(db.Integer, nullable=False, default=0)
    remaining_count = db.Column(db.Integer, nullable=False, default=0)

    seat_type = db.relationship("SeatType")


class Passenger(db.Model):
    __tablename__ = "passenger"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    name = db.Column(db.String(50), nullable=False)
    id_card = db.Column(db.String(30), nullable=False)
    phone = db.Column(db.String(20), nullable=False)


class TicketOrder(db.Model):
    __tablename__ = "ticket_order"

    id = db.Column(db.Integer, primary_key=True)
    order_no = db.Column(db.String(40), unique=True, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    passenger_id = db.Column(db.Integer, db.ForeignKey("passenger.id"), nullable=False)
    train_id = db.Column(db.Integer, db.ForeignKey("train.id"), nullable=False)
    inventory_id = db.Column(db.Integer, db.ForeignKey("ticket_inventory.id"), nullable=False)
    travel_date = db.Column(db.Date, nullable=False)
    from_station_id = db.Column(db.Integer, db.ForeignKey("station.id"), nullable=False)
    to_station_id = db.Column(db.Integer, db.ForeignKey("station.id"), nullable=False)
    seat_type_id = db.Column(db.Integer, db.ForeignKey("seat_type.id"), nullable=False)
    price = db.Column(db.Numeric(10, 2), nullable=False)
    status = db.Column(db.String(20), nullable=False, default="已支付")
    created_at = db.Column(db.DateTime, default=datetime.now)

    passenger = db.relationship("Passenger")
    train = db.relationship("Train")
    inventory = db.relationship("TicketInventory")
    from_station = db.relationship("Station", foreign_keys=[from_station_id])
    to_station = db.relationship("Station", foreign_keys=[to_station_id])
    seat_type = db.relationship("SeatType")


class OperationLog(db.Model):
    __tablename__ = "operation_log"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, nullable=True)
    action = db.Column(db.String(80), nullable=False)
    detail = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.now)
