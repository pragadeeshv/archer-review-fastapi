from langchain_core.tools import tool
from sqlalchemy import select
from sqlalchemy.orm import joinedload, selectinload

from app.database import async_session
from app.models.order import Order
from app.models.order_item import OrderItem
from app.models.user import User


@tool
async def get_order_details(email: str) -> str:
    """Fetch order history for a user by their email address. Returns recent orders with order number, status, amount, and product details."""
    async with async_session() as db:
        stmt = select(User).where(User.email == email.lower().strip())
        result = await db.execute(stmt)
        user = result.scalars().first()

    if not user:
        return f"No user found with email: {email}"

    async with async_session() as db:
        stmt = (
            select(Order)
            .where(Order.user_id == user.id)
            .options(
                selectinload(Order.items).joinedload(OrderItem.product),
                selectinload(Order.items).joinedload(OrderItem.product_variant),
            )
            .order_by(Order.created_at.desc())
            .limit(10)
        )
        result = await db.execute(stmt)
        orders = result.scalars().unique().all()

    if not orders:
        return f"No orders found for {user.first_name} {user.last_name}"

    lines = [f"Found {len(orders)} recent order(s) for {user.first_name} {user.last_name}:"]
    for order in orders:
        items_desc = []
        for item in order.items:
            name = ""
            validity = None
            if item.product_variant:
                name = item.product_variant.display_name or item.product_variant.variant_name
                validity = item.product_variant.validity_days
            elif item.product:
                name = item.product.product_name
                validity = item.product.validity_days
            if name:
                desc = f"{name} (${item.product_price:.2f})" if item.product_price else name
                if validity:
                    desc += f" [{validity} days]"
                items_desc.append(desc)

        order_line = (
            f"- Order #{order.order_number} | Status: {order.order_status} | "
            f"Amount: ${order.amount_paid:.2f} | Payment: {order.payment_mode} | "
            f"Date: {order.created_at}"
        )
        if items_desc:
            order_line += f" | Items: {', '.join(items_desc)}"
        lines.append(order_line)

    return "\n".join(lines)
