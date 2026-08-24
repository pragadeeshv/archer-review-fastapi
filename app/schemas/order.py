from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class ProductSchema(BaseModel):
    id: int
    product_name: Optional[str] = None
    product_price: Optional[float] = None
    currency: Optional[str] = None
    validity_days: Optional[int] = None
    product_type: Optional[str] = None

    model_config = {"from_attributes": True}


class ProductVariantSchema(BaseModel):
    id: int
    variant_name: Optional[str] = None
    display_name: Optional[str] = None
    price: Optional[float] = None
    currency: Optional[str] = None
    validity_days: Optional[int] = None
    product_type: Optional[str] = None

    model_config = {"from_attributes": True}


class OrderItemSchema(BaseModel):
    id: int
    product_price: Optional[float] = None
    is_activated: Optional[int] = None
    product: Optional[ProductSchema] = None
    product_variant: Optional[ProductVariantSchema] = None

    model_config = {"from_attributes": True}


class OrderSchema(BaseModel):
    id: int
    order_number: Optional[str] = None
    order_status: Optional[str] = None
    payment_mode: Optional[str] = None
    amount_paid: Optional[float] = None
    total_amount: Optional[float] = None
    without_discount_price: Optional[float] = None
    amount_paid_in_wallet: Optional[float] = None
    refund_status: Optional[str] = None
    refund_amount: Optional[float] = None
    created_at: Optional[datetime] = None
    items: list[OrderItemSchema] = []

    model_config = {"from_attributes": True}


class OrderListResponse(BaseModel):
    success: bool = True
    data: dict[str, list[OrderSchema]]
