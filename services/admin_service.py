from sqlalchemy import func

from models import TicketInventory, TicketOrder, Train, User, db


def dashboard_stats():
    return {
        "user_count": User.query.filter_by(role="user").count(),
        "train_count": Train.query.count(),
        "order_count": TicketOrder.query.count(),
        "sales_amount": db.session.query(func.coalesce(func.sum(TicketOrder.price), 0))
        .filter(TicketOrder.status == "已支付")
        .scalar(),
    }


def inventory_rows():
    return TicketInventory.query.join(Train).order_by(TicketInventory.travel_date.desc(), Train.train_no.asc()).all()
