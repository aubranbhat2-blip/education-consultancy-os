from uuid import uuid4
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.database import Base, get_db
from app.main import app


def test_temp_sqlite_override_wires_cleanly(tmp_path):
    db_path = tmp_path / "test_consultancy.db"
    engine = create_engine(
        f"sqlite:///{db_path}",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    try:
        client = TestClient(app)
        res = client.get(f"/api/v1/documents/{uuid4()}")
        assert res.status_code == 401
    finally:
        app.dependency_overrides.clear()
        engine.dispose()
from uuid import uuid4


def test_invalid_bearer_token_rejected(sqlite_client):
    client, _ = sqlite_client
    res = client.get(
        f"/api/v1/documents/{uuid4()}/download",
        headers={"Authorization": "Bearer not-a-valid-token"},
    )
    assert res.status_code in (401, 403)


def test_missing_document_returns_401_without_auth(sqlite_client):
    client, _ = sqlite_client
    res = client.get(f"/api/v1/documents/{uuid4()}")
    assert res.status_code == 401
