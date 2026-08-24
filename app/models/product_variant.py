from sqlalchemy import Column, Float, Integer, String

from app.models.country import Base


class ProductVariant(Base):
    __tablename__ = "product_variants"

    id = Column(Integer, primary_key=True)
    product_id = Column(Integer)
    variant_name = Column(String(255))
    display_name = Column(String(255))
    price = Column(Float)
    currency = Column(String(10))
    validity_days = Column(Integer)
    product_type = Column(String(50))
