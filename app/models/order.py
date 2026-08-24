from sqlalchemy import Column, DateTime, Float, Integer, String
from sqlalchemy.orm import relationship

from app.models.country import Base


class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True)
    order_number = Column(String(255))
    payment_mode = Column(String(50))
    user_id = Column(Integer)
    order_status = Column(String(50))
    amount_paid = Column(Float)
    total_amount = Column(Float)
    is_added_by_admin = Column(Integer, default=0)
    created_at = Column(DateTime)
    updated_at = Column(DateTime)

    items = relationship(
        "OrderItem",
        primaryjoin="Order.id == foreign(OrderItem.order_id)",
        lazy="noload",
    )
