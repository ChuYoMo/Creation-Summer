from flask_sqlalchemy import SQLAlchemy


db = SQLAlchemy()


from .entities import (  # noqa: E402,F401
    OperationLog,
    Passenger,
    SeatType,
    Station,
    TicketInventory,
    TicketOrder,
    Train,
    TrainStation,
    User,
)
