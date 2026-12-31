from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

ApplicationStatus = Literal[
    "DRAFT",
    "DOCUMENTS_PENDING",
    "SUBMITTED",
    "UNDER_REVIEW",
    "CONDITIONAL_OFFER",
    "UNCONDITIONAL_OFFER",
    "REJECTED",
    "WITHDRAWN",
]


class ApplicationCreate(BaseModel):
    lead_id: UUID
    university: str = Field(min_length=2, max_length=200)
    program: str = Field(min_length=2, max_length=200)
    country: str = Field(min_length=2, max_length=100)
    intake: str = Field(min_length=2, max_length=50)
    portal_ref: str | None = Field(default=None, max_length=100)
    notes: str | None = None


class ApplicationUpdate(BaseModel):
    university: str | None = Field(default=None, min_length=2, max_length=200)
    program: str | None = Field(default=None, min_length=2, max_length=200)
    country: str | None = Field(default=None, min_length=2, max_length=100)
    intake: str | None = Field(default=None, min_length=2, max_length=50)
    status: ApplicationStatus | None = None
    portal_ref: str | None = Field(default=None, max_length=100)
    notes: str | None = None


class ApplicationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    tenant_id: UUID
    lead_id: UUID
    university: str
    program: str
    country: str
    intake: str
    status: str
    portal_ref: str | None
    notes: str | None
    created_at: datetime
    updated_at: datetime
