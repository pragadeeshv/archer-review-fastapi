from sqlalchemy import Column, Float, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from app.models.country import Base


class OrderItem(Base):
    __tablename__ = "order_items"

    id = Column(Integer, primary_key=True)
    order_id = Column(Integer, ForeignKey("orders.id"))
    product_id = Column(Integer, ForeignKey("products.id"))
    product_variant_id = Column(Integer, ForeignKey("product_variants.id"))
    product_price = Column(Float)
    is_activated = Column(Integer)

    product = relationship(
        "Product",
        primaryjoin="OrderItem.product_id == Product.id",
        foreign_keys=[product_id],
        uselist=False,
        lazy="noload",
    )
    product_variant = relationship(
        "ProductVariant",
        primaryjoin="OrderItem.product_variant_id == ProductVariant.id",
        foreign_keys=[product_variant_id],
        uselist=False,
        lazy="noload",
    )
