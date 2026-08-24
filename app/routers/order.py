from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.order import OrderListResponse, OrderSchema
from app.services.order_service import get_user_orders

router = APIRouter(prefix="/api/v1", tags=["Orders"])


@router.get(
    "/user/{user_id}/orders",
    response_model=OrderListResponse,
    responses={404: {"model": dict}},
)
async def fetch_user_orders(
    user_id: int,
    db: AsyncSession = Depends(get_db),
):
    orders = await get_user_orders(db, user_id)

    if not orders:
        return JSONResponse(
            status_code=404,
            content={"success": False, "message": "No orders found for this user"},
        )

    order_list = [OrderSchema.model_validate(order) for order in orders]
    return OrderListResponse(data={"orders": order_list})
