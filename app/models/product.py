from sqlalchemy import Column, Float, Integer, String

from app.models.country import Base


class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True)
    product_name = Column(String(255))
    product_price = Column(Float)
    currency = Column(String(10))
    validity_days = Column(Integer)
    product_type = Column(String(50))
