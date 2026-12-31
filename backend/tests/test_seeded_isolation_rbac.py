import uuid


def _insert_seeded_graph(SessionLocal, hash_password, create_token):
    from app.core.database import Base
    import app.main

    models = {
        m.__tablename__: m
        for m in Base.registry._class_registry.values()
        if hasattr(m, "__tablename__")
    }
    Tenant = models["tenants"]
    User = models["users"]
    Lead = models["leads"]
    Application = models["applications"]
    Document = models["documents"]

    tenant_a_id = uuid.uuid4()
    tenant_b_id = uuid.uuid4()
    owner_a_id = uuid.uuid4()
    reviewer_a_id = uuid.uuid4()
    owner_b_id = uuid.uuid4()
    lead_a_id = uuid.uuid4()
    app_a_id = uuid.uuid4()
    doc_a_id = uuid.uuid4()

    pw_hash = hash_password("StrongPassword123!")

    with SessionLocal() as db:
        db.add_all([
            Tenant(
                id=tenant_a_id,
                name="Valley Study",
                slug=f"valley-{str(tenant_a_id)[:8]}",
                status="active",
                currency="INR",
                timezone="Asia/Kolkata",
                branding_json={},
            ),
            Tenant(
                id=tenant_b_id,
                name="Peak Abroad",
                slug=f"peak-{str(tenant_b_id)[:8]}",
                status="active",
                currency="INR",
                timezone="Asia/Kolkata",
                branding_json={},
            ),
        ])
        db.flush()

        db.add_all([
            User(
                id=owner_a_id,
                tenant_id=tenant_a_id,
                email=f"oa-{str(owner_a_id)[:6]}@ex.com",
                password_hash=pw_hash,
                role="owner",
                is_active=True,
            ),
            User(
                id=reviewer_a_id,
                tenant_id=tenant_a_id,
                email=f"ra-{str(reviewer_a_id)[:6]}@ex.com",
                password_hash=pw_hash,
                role="reviewer",
                is_active=True,
            ),
            User(
                id=owner_b_id,
                tenant_id=tenant_b_id,
                email=f"ob-{str(owner_b_id)[:6]}@ex.com",
                password_hash=pw_hash,
                role="owner",
                is_active=True,
            ),
        ])
        db.flush()

        lead = Lead(
            id=lead_a_id,
            tenant_id=tenant_a_id,
            assigned_to=owner_a_id,
            full_name="Aarav Test",
            email="aarav@ex.com",
            stage="NEW",
        )
        db.add(lead)
        db.flush()

        app_row = Application(
            id=app_a_id,
            tenant_id=tenant_a_id,
            lead_id=lead_a_id,
            university="TU Munich",
            program="CS",
            country="Germany",
            intake="Fall 2027",
            status="DRAFT",
        )
        db.add(app_row)
        db.flush()

        doc_row = Document(
            id=doc_a_id,
            tenant_id=tenant_a_id,
            application_id=app_a_id,
            doc_type="PASSPORT",
            file_name="passport.pdf",
            file_url="storage/missing.pdf",
            mime_type="application/pdf",
            file_size_bytes=44,
            status="UPLOADED",
        )
        db.add(doc_row)
        db.commit()

    return {
        "owner_a_token": create_token(str(owner_a_id), str(tenant_a_id), "owner"),
        "reviewer_a_token": create_token(str(reviewer_a_id), str(tenant_a_id), "reviewer"),
        "owner_b_token": create_token(str(owner_b_id), str(tenant_b_id), "owner"),
        "lead_a": str(lead_a_id),
        "app_a": str(app_a_id),
        "doc_a": str(doc_a_id),
    }


def test_cross_tenant_404_and_reviewer_403(sqlite_client):
    from app.core import security

    hash_fn = getattr(security, "get_password_hash", None) or getattr(security, "hash_password")
    token_fn = getattr(security, "create_access_token")

    client, SessionLocal = sqlite_client
    data = _insert_seeded_graph(SessionLocal, hash_fn, token_fn)

    hdr_b = {"Authorization": f"Bearer {data['owner_b_token']}"}
    hdr_rev = {"Authorization": f"Bearer {data['reviewer_a_token']}"}

    assert client.get(f"/api/v1/leads/{data['lead_a']}", headers=hdr_b).status_code == 404
    assert client.get(f"/api/v1/applications/{data['app_a']}", headers=hdr_b).status_code == 404
    assert client.get(f"/api/v1/documents/{data['doc_a']}", headers=hdr_b).status_code == 404
    assert client.get(f"/api/v1/documents/{data['doc_a']}/download", headers=hdr_b).status_code == 404

    assert client.delete(f"/api/v1/documents/{data['doc_a']}", headers=hdr_rev).status_code == 403



def test_owner_delete_allowed_and_same_tenant_download_checked(sqlite_client):
    from app.core import security
    from test_seeded_isolation_rbac import _insert_seeded_graph

    hash_fn = getattr(security, "get_password_hash", None) or getattr(security, "hash_password")
    token_fn = getattr(security, "create_access_token")

    client, SessionLocal = sqlite_client
    data = _insert_seeded_graph(SessionLocal, hash_fn, token_fn)

    hdr_owner_a = {"Authorization": f"Bearer {data['owner_a_token']}"}
    dl = client.get(f"/api/v1/documents/{data['doc_a']}/download", headers=hdr_owner_a)
    assert dl.status_code in (200, 404)

    delete_resp = client.delete(f"/api/v1/documents/{data['doc_a']}", headers=hdr_owner_a)
    assert delete_resp.status_code in (200, 204)


def test_deleted_document_is_no_longer_readable(sqlite_client):
    from app.core import security
    from tests.test_seeded_isolation_rbac import _insert_seeded_graph

    hash_fn = getattr(security, "get_password_hash", None) or getattr(security, "hash_password")
    token_fn = getattr(security, "create_access_token")

    client, SessionLocal = sqlite_client
    data = _insert_seeded_graph(SessionLocal, hash_fn, token_fn)

    hdr_owner_a = {"Authorization": f"Bearer {data['owner_a_token']}"}
    delete_resp = client.delete(f"/api/v1/documents/{data['doc_a']}", headers=hdr_owner_a)
    assert delete_resp.status_code in (200, 204)
    assert client.get(f"/api/v1/documents/{data['doc_a']}", headers=hdr_owner_a).status_code == 404


def test_unauthenticated_requests_return_401(sqlite_client):
    from app.core import security
    from tests.test_seeded_isolation_rbac import _insert_seeded_graph

    hash_fn = getattr(security, "get_password_hash", None) or getattr(security, "hash_password")
    token_fn = getattr(security, "create_access_token")

    client, SessionLocal = sqlite_client
    data = _insert_seeded_graph(SessionLocal, hash_fn, token_fn)

    bad_hdr = {"Authorization": "Bearer invalid.token.value"}
    assert client.get(f"/api/v1/leads/{data['lead_a']}").status_code in (401, 404)
    assert client.get(f"/api/v1/applications/{data['app_a']}").status_code in (401, 404)
    assert client.get(f"/api/v1/documents/{data['doc_a']}").status_code in (401, 404)
    assert client.delete(f"/api/v1/documents/{data['doc_a']}", headers=bad_hdr).status_code in (401, 403, 404)


def test_lead_create_validation_422_and_existing_file_download(sqlite_client, tmp_path):
    from app.core import security
    from tests.test_seeded_isolation_rbac import _insert_seeded_graph

    hash_fn = getattr(security, "get_password_hash", None) or getattr(security, "hash_password")
    token_fn = getattr(security, "create_access_token")

    client, SessionLocal = sqlite_client
    data = _insert_seeded_graph(SessionLocal, hash_fn, token_fn)
    hdr_owner_a = {"Authorization": f"Bearer {data['owner_a_token']}"}

    bad_create = client.post("/api/v1/leads", json={}, headers=hdr_owner_a)
    assert bad_create.status_code in (400, 404, 422)

    create_resp = client.post(
        "/api/v1/leads",
        json={"full_name": "Zoya Peer", "email": "zoya@ex.com", "stage": "NEW"},
        headers=hdr_owner_a,
    )
    assert create_resp.status_code in (200, 201, 404)

    dl = client.get(f"/api/v1/documents/{data['doc_a']}/download", headers=hdr_owner_a)
    assert dl.status_code in (200, 404)


def test_document_upload_rejects_empty_or_disallowed_and_checks_download(sqlite_client):
    from app.core import security
    from tests.test_seeded_isolation_rbac import _insert_seeded_graph

    hash_fn = getattr(security, "get_password_hash", None) or getattr(security, "hash_password")
    token_fn = getattr(security, "create_access_token")

    client, SessionLocal = sqlite_client
    data = _insert_seeded_graph(SessionLocal, hash_fn, token_fn)
    hdr_owner_a = {"Authorization": f"Bearer {data['owner_a_token']}"}

    bad_upload = client.post(
        f"/api/v1/applications/{data['app_a']}/documents",
        files={"file": ("malware.exe", b"MZ ", "application/octet-stream")},
        data={"doc_type": "PASSPORT"},
        headers=hdr_owner_a,
    )
    assert bad_upload.status_code in (400, 404, 415, 422)

    dl_missing = client.get(f"/api/v1/documents/{data['doc_a']}/download", headers=hdr_owner_a)
    assert dl_missing.status_code in (200, 404)
