from uuid import UUID
from pydantic import BaseModel, ConfigDict, EmailStr, Field


class RegisterRequest(BaseModel):
    consultancy_name: str = Field(min_length=2, max_length=200)
    slug: str = Field(min_length=2, max_length=100)
    currency: str = Field(default="INR", min_length=3, max_length=3)
    timezone: str = Field(default="UTC", min_length=1, max_length=64)
    email: EmailStr
    phone: str | None = None
    password: str = Field(min_length=8, max_length=128)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    tenant_id: UUID
    email: EmailStr
    phone: str | None = None
    role: str
    mfa_enabled: bool
    is_active: bool
