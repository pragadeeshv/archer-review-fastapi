from sqlalchemy import Column, Float, Integer

from app.models.country import Base


class UserWallet(Base):
    __tablename__ = "user_wallet"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer)
    wallet_amount = Column(Float, default=0)
