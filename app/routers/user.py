from fastapi import APIRouter, Depends, Query
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.user import (
    ErrorResponse,
    UserLookupResponse,
    UserLookupSchema,
    UserProfileResponse,
    UserProfileSchema,
)
from app.services.user_service import get_user_by_email, get_user_profile

router = APIRouter(prefix="/api/v1", tags=["User Profile"])


@router.get(
    "/user/{user_id}/profile",
    response_model=UserProfileResponse,
    responses={404: {"model": ErrorResponse}},
)
async def fetch_user_profile(
    user_id: int,
    db: AsyncSession = Depends(get_db),
):
    user = await get_user_profile(db, user_id)

    if not user:
        return JSONResponse(
            status_code=404,
            content={"success": False, "message": "User not found"},
        )

    profile = UserProfileSchema.model_validate(user)
    return UserProfileResponse(data={"user": profile})


@router.get(
    "/user/lookup",
    response_model=UserLookupResponse,
    responses={404: {"model": ErrorResponse}},
)
async def lookup_user_by_email(
    email: str = Query(..., description="Email address to look up"),
    db: AsyncSession = Depends(get_db),
):
    user = await get_user_by_email(db, email)

    if not user:
        return JSONResponse(
            status_code=404,
            content={"success": False, "message": "User not found for the given email"},
        )

    user_data = UserLookupSchema.model_validate(user)
    return UserLookupResponse(data={"user": user_data})
