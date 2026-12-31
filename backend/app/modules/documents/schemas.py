from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

DocumentStatus = Literal["PENDING", "UPLOADED", "VERIFIED", "REJECTED"]


class DocumentCreate(BaseModel):
    application_id: UUID
    doc_type: str = Field(min_length=2, max_length=50)
    file_name: str = Field(min_length=1, max_length=255)
    file_url: str | None = None
    mime_type: str | None = Field(default=None, max_length=100)
    file_size_bytes: int | None = Field(default=None, ge=0)
    notes: str | None = None


class DocumentUpdate(BaseModel):
    doc_type: str | None = Field(default=None, min_length=2, max_length=50)
    file_name: str | None = Field(default=None, min_length=1, max_length=255)
    file_url: str | None = None
    mime_type: str | None = Field(default=None, max_length=100)
    file_size_bytes: int | None = Field(default=None, ge=0)
    status: DocumentStatus | None = None
    notes: str | None = None


class DocumentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    tenant_id: UUID
    application_id: UUID
    doc_type: str
    file_name: str
    file_url: str | None
    mime_type: str | None
    file_size_bytes: int | None
    status: str
    notes: str | None
    created_at: datetime
    updated_at: datetime
