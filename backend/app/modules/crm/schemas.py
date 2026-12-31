from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field

LeadStage = Literal[
    "NEW",
    "CONTACTED",
    "COUNSELLED",
    "APPLIED",
    "OFFER",
    "VISA",
    "ENROLLED",
    "LOST",
]


class LeadCreate(BaseModel):
    full_name: str = Field(min_length=2, max_length=200)
    email: EmailStr | None = None
    phone: str | None = Field(default=None, max_length=32)
    target_country: str | None = Field(default=None, max_length=100)
    intake: str | None = Field(default=None, max_length=50)
    source: str | None = Field(default=None, max_length=64)
    notes: str | None = None
    assigned_to: UUID | None = None


class LeadUpdate(BaseModel):
    full_name: str | None = Field(default=None, min_length=2, max_length=200)
    email: EmailStr | None = None
    phone: str | None = Field(default=None, max_length=32)
    target_country: str | None = Field(default=None, max_length=100)
    intake: str | None = Field(default=None, max_length=50)
    stage: LeadStage | None = None
    source: str | None = Field(default=None, max_length=64)
    notes: str | None = None
    assigned_to: UUID | None = None


class LeadResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    tenant_id: UUID
    assigned_to: UUID | None
    full_name: str
    email: str | None
    phone: str | None
    target_country: str | None
    intake: str | None
    stage: str
    source: str | None
    notes: str | None
    created_at: datetime
    updated_at: datetime
