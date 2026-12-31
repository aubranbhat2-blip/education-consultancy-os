from pathlib import Path
from uuid import uuid4

from fastapi.testclient import TestClient

from app.main import app


def test_openapi_has_core_routes():
    paths = app.openapi()["paths"]
    for expected in [
        "/api/v1/documents",
        "/api/v1/documents/{document_id}/upload",
        "/api/v1/documents/{document_id}/download",
    ]:
        assert expected in paths, f"Missing route: {expected}"


def test_storage_gitignore_present():
    repo_gitignore = Path(__file__).resolve().parents[2] / ".gitignore"
    if repo_gitignore.exists():
        content = repo_gitignore.read_text(encoding="utf-8")
        assert "storage/" in content


def test_unauthenticated_document_endpoints_rejected():
    client = TestClient(app)
    doc_id = uuid4()
    assert client.get("/api/v1/documents").status_code == 401
    assert client.get(f"/api/v1/documents/{doc_id}/download").status_code == 401
    assert client.delete(f"/api/v1/documents/{doc_id}").status_code == 401
