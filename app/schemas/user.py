from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, computed_field


class CountrySchema(BaseModel):
    id: int
    country_name: Optional[str] = None
    iso2: Optional[str] = None

    model_config = {"from_attributes": True}


class StateSchema(BaseModel):
    id: int
    state_name: Optional[str] = None
    abbreviation: Optional[str] = None

    model_config = {"from_attributes": True}


class SchoolSchema(BaseModel):
    id: int
    school_name: Optional[str] = None

    model_config = {"from_attributes": True}


class WalletSchema(BaseModel):
    id: int
    wallet_amount: Optional[float] = None

    model_config = {"from_attributes": True}


class UserMetaSchema(BaseModel):
    id: int
    payload: Optional[dict[str, Any]] = None

    model_config = {"from_attributes": True}


class UserProfileSchema(BaseModel):
    id: int
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    country_code: Optional[str] = None
    user_type: Optional[str] = None
    address1: Optional[str] = None
    address2: Optional[str] = None
    city: Optional[str] = None
    zipcode: Optional[str] = None
    graduation_year: Optional[str] = None
    exam_date: Optional[datetime] = None
    is_active: Optional[bool] = None
    is_email_verified: Optional[bool] = None
    created_at: Optional[datetime] = None
    wallet: Optional[WalletSchema] = None
    country: Optional[CountrySchema] = None
    state: Optional[StateSchema] = None
    graduation_country: Optional[CountrySchema] = None
    school: Optional[SchoolSchema] = None
    user_meta: Optional[UserMetaSchema] = None

    @computed_field
    @property
    def full_name(self) -> str:
        first = self.first_name or ""
        last = self.last_name or ""
        return f"{first} {last}".strip()

    model_config = {"from_attributes": True}


class UserProfileResponse(BaseModel):
    success: bool = True
    data: dict[str, UserProfileSchema]


class ErrorResponse(BaseModel):
    success: bool = False
    message: str


class UserLookupSchema(BaseModel):
    id: int
    email: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None

    model_config = {"from_attributes": True}


class UserLookupResponse(BaseModel):
    success: bool = True
    data: dict[str, UserLookupSchema]
