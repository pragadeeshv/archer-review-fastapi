from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload, selectinload

from app.models.order import Order
from app.models.order_item import OrderItem


async def get_user_orders(db: AsyncSession, user_id: int) -> list[Order]:
    stmt = (
        select(Order)
        .where(Order.user_id == user_id)
        .where(Order.order_status == "completed")
        .where(Order.is_added_by_admin == 0)
        .options(
            selectinload(Order.items).options(
                joinedload(OrderItem.product),
                joinedload(OrderItem.product_variant),
            )
        )
        .order_by(Order.created_at.desc())
    )
    result = await db.execute(stmt)
    return list(result.scalars().unique().all())
