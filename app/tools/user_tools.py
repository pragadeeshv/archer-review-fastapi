import json

from langchain_core.tools import tool
from sqlalchemy import select
from sqlalchemy.orm import joinedload, selectinload

from app.database import async_session
from app.models.user import User


@tool
async def get_user_info(email: str) -> str:
    """Look up a user by email and return their full profile (name, phone, address, school, wallet, etc.) in one step."""
    async with async_session() as db:
        stmt = select(User).where(User.email == email.lower().strip())
        result = await db.execute(stmt)
        user = result.scalars().first()

    if not user:
        return json.dumps({"found": False, "error": f"No user found with email: {email}"})

    async with async_session() as db:
        stmt = (
            select(User)
            .where(User.id == user.id)
            .options(
                selectinload(User.wallet),
                joinedload(User.country),
                joinedload(User.state),
                joinedload(User.graduation_country),
                joinedload(User.school),
                selectinload(User.user_meta),
            )
        )
        result = await db.execute(stmt)
        user = result.scalars().first()

    profile = {
        "found": True,
        "id": user.id,
        "first_name": user.first_name,
        "last_name": user.last_name,
        "full_name": f"{user.first_name or ''} {user.last_name or ''}".strip(),
        "email": user.email,
        "phone": user.phone,
        "country_code": user.country_code,
        "user_type": user.user_type,
        "address1": user.address1,
        "address2": user.address2,
        "city": user.city,
        "zipcode": user.zipcode,
        "graduation_year": user.graduation_year,
        "exam_date": str(user.exam_date) if user.exam_date else None,
        "is_active": user.is_active,
        "is_email_verified": user.is_email_verified,
        "created_at": str(user.created_at) if user.created_at else None,
        "wallet": {"id": user.wallet.id, "wallet_amount": float(user.wallet.wallet_amount)} if user.wallet and user.wallet.wallet_amount is not None else None,
        "country": {"id": user.country.id, "country_name": user.country.country_name, "iso2": user.country.iso2} if user.country else None,
        "state": {"id": user.state.id, "state_name": user.state.state_name, "abbreviation": user.state.abbreviation} if user.state else None,
        "graduation_country": {"id": user.graduation_country.id, "country_name": user.graduation_country.country_name, "iso2": user.graduation_country.iso2} if user.graduation_country else None,
        "school": {"id": user.school.id, "school_name": user.school.school_name} if user.school else None,
    }

    summary_parts = [
        f"User ID: {user.id}",
        f"Name: {profile['full_name']}",
        f"Email: {user.email}",
        f"Phone: {user.country_code} {user.phone}" if user.phone else None,
        f"Type: {user.user_type}" if user.user_type else None,
        f"Address: {user.address1}, {user.city}, {user.zipcode}" if user.address1 else None,
        f"Country: {user.country.country_name}" if user.country else None,
        f"State: {user.state.state_name}" if user.state else None,
        f"School: {user.school.school_name}" if user.school else None,
        f"Graduation Country: {user.graduation_country.country_name}" if user.graduation_country else None,
        f"Graduation Year: {user.graduation_year}" if user.graduation_year else None,
        f"Exam Date: {user.exam_date}" if user.exam_date else None,
        f"Active: {user.is_active}",
        f"Email Verified: {user.is_email_verified}",
        f"Wallet: ${user.wallet.wallet_amount:.2f}" if user.wallet and user.wallet.wallet_amount is not None else None,
        f"Created: {user.created_at}" if user.created_at else None,
    ]

    profile["_summary"] = ", ".join(p for p in summary_parts if p is not None)

    return json.dumps(profile, default=str)
