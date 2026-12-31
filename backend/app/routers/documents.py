import re
from pathlib import Path
from uuid import UUID

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile, status
from fastapi.responses import FileResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.applications.models import Application
from app.modules.auth.models import User
from app.modules.documents.models import Document
from app.modules.documents.schemas import (
    DocumentCreate,
    DocumentResponse,
    DocumentStatus,
    DocumentUpdate,
)
from app.core.deps import require_roles
from app.routers.auth import get_current_user

router = APIRouter(prefix="/documents")


@router.post("", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
def create_document(
    payload: DocumentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    application = db.scalar(
        select(Application).where(
            Application.id == payload.application_id,
            Application.tenant_id == current_user.tenant_id,
        )
    )
    if not application:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Application not found in this tenant",
        )

    doc = Document(
        **payload.model_dump(),
        tenant_id=current_user.tenant_id,
        status="UPLOADED" if payload.file_url else "PENDING",
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)
    return doc


@router.get("", response_model=list[DocumentResponse])
def list_documents(
    application_id: UUID | None = Query(default=None),
    doc_type: str | None = Query(default=None),
    doc_status: DocumentStatus | None = Query(default=None, alias="status"),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    stmt = select(Document).where(Document.tenant_id == current_user.tenant_id)
    if application_id:
        stmt = stmt.where(Document.application_id == application_id)
    if doc_type:
        stmt = stmt.where(Document.doc_type.ilike(doc_type))
    if doc_status:
        stmt = stmt.where(Document.status == doc_status)
    stmt = stmt.order_by(Document.created_at.desc()).limit(limit).offset(offset)
    return list(db.scalars(stmt).all())


@router.get("/{document_id}", response_model=DocumentResponse)
def get_document(
    document_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    doc = db.scalar(
        select(Document).where(
            Document.id == document_id,
            Document.tenant_id == current_user.tenant_id,
        )
    )
    if not doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found",
        )
    return doc


@router.patch("/{document_id}", response_model=DocumentResponse)
def update_document(
    document_id: UUID,
    payload: DocumentUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    doc = db.scalar(
        select(Document).where(
            Document.id == document_id,
            Document.tenant_id == current_user.tenant_id,
        )
    )
    if not doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found",
        )

    updates = payload.model_dump(exclude_unset=True)
    if updates.get("status") in {"VERIFIED", "REJECTED"}:
        role = (getattr(current_user, "role", None) or "").strip().lower()
        if role not in {"owner", "admin", "reviewer"}:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Document verification requires owner, admin, or reviewer role",
            )
    for field, value in updates.items():
        setattr(doc, field, value)

    db.commit()
    db.refresh(doc)
    return doc


@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_document(
    document_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("owner", "admin")),
):
    doc = db.scalar(
        select(Document).where(
            Document.id == document_id,
            Document.tenant_id == current_user.tenant_id,
        )
    )
    if not doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found",
        )

    db.delete(doc)
    db.commit()


ALLOWED_MIME_TYPES = {
    "application/pdf",
    "image/jpeg",
    "image/png",
    "image/webp",
}
MAX_UPLOAD_BYTES = 10 * 1024 * 1024  # 10 MB
STORAGE_ROOT = Path("storage")


def _safe_filename(name: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9._-]", "_", Path(name or "upload.bin").name)
    return cleaned[:180] or "upload.bin"


@router.post("/{document_id}/upload", response_model=DocumentResponse)
async def upload_document_file(
    document_id: UUID,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    doc = db.scalar(
        select(Document).where(
            Document.id == document_id,
            Document.tenant_id == current_user.tenant_id,
        )
    )
    if not doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found",
        )

    content_type = (file.content_type or "").lower()
    if content_type not in ALLOWED_MIME_TYPES:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail=f"Unsupported file type: {content_type or 'unknown'}",
        )

    data = await file.read()
    if not data:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Empty file")
    if len(data) > MAX_UPLOAD_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="File exceeds 10 MB limit",
        )

    safe_name = _safe_filename(file.filename or doc.file_name)
    dest_dir = STORAGE_ROOT / str(current_user.tenant_id) / str(doc.application_id)
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest_path = dest_dir / f"{doc.id}_{safe_name}"
    dest_path.write_bytes(data)

    doc.file_name = safe_name
    doc.file_url = dest_path.as_posix()
    doc.mime_type = content_type
    doc.file_size_bytes = len(data)
    if doc.status == "PENDING":
        doc.status = "UPLOADED"

    db.commit()
    db.refresh(doc)
    return doc


@router.get("/{document_id}/download")
def download_document_file(
    document_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    doc = db.scalar(
        select(Document).where(
            Document.id == document_id,
            Document.tenant_id == current_user.tenant_id,
        )
    )
    if not doc or not doc.file_url:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document file not found",
        )

    storage_root = STORAGE_ROOT.resolve()
    tenant_root = (storage_root / str(current_user.tenant_id)).resolve()
    target_path = (storage_root / Path(doc.file_url).relative_to(STORAGE_ROOT)).resolve() if Path(doc.file_url).parts and Path(doc.file_url).parts[0] == STORAGE_ROOT.name else (Path(doc.file_url)).resolve()

    if tenant_root not in target_path.parents or not target_path.is_file():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Stored file missing",
        )

    return FileResponse(
        path=target_path,
        media_type=doc.mime_type or "application/octet-stream",
        filename=doc.file_name,
    )
