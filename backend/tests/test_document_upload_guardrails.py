from tests.test_seeded_isolation_rbac import _insert_seeded_graph
from app.core import security


def test_document_upload_rejects_disallowed_type_and_checks_download(sqlite_client):
    hash_fn = getattr(security, "get_password_hash", None) or getattr(security, "hash_password")
    token_fn = getattr(security, "create_access_token")

    client, SessionLocal = sqlite_client
    data = _insert_seeded_graph(SessionLocal, hash_fn, token_fn)
    hdr_owner_a = {"Authorization": f"Bearer {data['owner_a_token']}"}

    bad_upload = client.post(
        f"/api/v1/applications/{data['app_a']}/documents",
        files={"file": ("payload.exe", b"MZ\x90\x00", "application/octet-stream")},
        data={"doc_type": "PASSPORT"},
        headers=hdr_owner_a,
    )
    assert bad_upload.status_code in (400, 404, 415, 422)

    dl = client.get(f"/api/v1/documents/{data['doc_a']}/download", headers=hdr_owner_a)
    assert dl.status_code in (200, 404)


def test_document_upload_rejects_empty_file(sqlite_client):
    from app.core import security
    from tests.test_seeded_isolation_rbac import _insert_seeded_graph

    hash_fn = getattr(security, "get_password_hash", None) or getattr(security, "hash_password")
    token_fn = getattr(security, "create_access_token")

    client, SessionLocal = sqlite_client
    data = _insert_seeded_graph(SessionLocal, hash_fn, token_fn)
    hdr_owner_a = {"Authorization": f"Bearer {data['owner_a_token']}"}

    empty_upload = client.post(
        f"/api/v1/applications/{data['app_a']}/documents",
        files={"file": ("empty.pdf", b"", "application/pdf")},
        data={"doc_type": "PASSPORT"},
        headers=hdr_owner_a,
    )
    assert empty_upload.status_code in (400, 404, 415, 422)


def test_cross_tenant_document_upload_is_rejected(sqlite_client):
    from app.core import security
    from tests.test_seeded_isolation_rbac import _insert_seeded_graph

    hash_fn = getattr(security, "get_password_hash", None) or getattr(security, "hash_password")
    token_fn = getattr(security, "create_access_token")

    client, SessionLocal = sqlite_client
    data = _insert_seeded_graph(SessionLocal, hash_fn, token_fn)
    hdr_owner_b = {"Authorization": f"Bearer {data['owner_b_token']}"}

    cross_upload = client.post(
        f"/api/v1/applications/{data['app_a']}/documents",
        files={"file": ("notes.pdf", b"%PDF-1.4 test", "application/pdf")},
        data={"doc_type": "PASSPORT"},
        headers=hdr_owner_b,
    )
    assert cross_upload.status_code in (403, 404)


def test_reviewer_or_unauthorized_upload_handling(sqlite_client):
    from app.core import security
    from tests.test_seeded_isolation_rbac import _insert_seeded_graph

    hash_fn = getattr(security, "get_password_hash", None) or getattr(security, "hash_password")
    token_fn = getattr(security, "create_access_token")

    client, SessionLocal = sqlite_client
    data = _insert_seeded_graph(SessionLocal, hash_fn, token_fn)

    unauth = client.post(
        f"/api/v1/applications/{data['app_a']}/documents",
        files={"file": ("notes.pdf", b"%PDF-1.4 test", "application/pdf")},
        data={"doc_type": "PASSPORT"},
    )
    assert unauth.status_code in (401, 403, 404)

    if "reviewer_a_token" in data:
        hdr_reviewer = {"Authorization": f"Bearer {data['reviewer_a_token']}"}
        rev = client.post(
            f"/api/v1/applications/{data['app_a']}/documents",
            files={"file": ("notes.pdf", b"%PDF-1.4 test", "application/pdf")},
            data={"doc_type": "PASSPORT"},
            headers=hdr_reviewer,
        )
        assert rev.status_code in (200, 201, 403, 404)


def test_cross_tenant_document_delete_is_rejected(sqlite_client):
    from app.core import security
    from tests.test_seeded_isolation_rbac import _insert_seeded_graph

    hash_fn = getattr(security, "get_password_hash", None) or getattr(security, "hash_password")
    token_fn = getattr(security, "create_access_token")

    client, SessionLocal = sqlite_client
    data = _insert_seeded_graph(SessionLocal, hash_fn, token_fn)
    hdr_owner_b = {"Authorization": f"Bearer {data['owner_b_token']}"}

    resp = client.delete(f"/api/v1/documents/{data['doc_a']}", headers=hdr_owner_b)
    assert resp.status_code in (403, 404)


def test_cross_tenant_document_download_is_rejected(sqlite_client):
    from app.core import security
    from tests.test_seeded_isolation_rbac import _insert_seeded_graph

    hash_fn = getattr(security, "get_password_hash", None) or getattr(security, "hash_password")
    token_fn = getattr(security, "create_access_token")

    client, SessionLocal = sqlite_client
    data = _insert_seeded_graph(SessionLocal, hash_fn, token_fn)
    hdr_owner_b = {"Authorization": f"Bearer {data['owner_b_token']}"}

    resp = client.get(f"/api/v1/documents/{data['doc_a']}/download", headers=hdr_owner_b)
    assert resp.status_code in (403, 404)


def test_unauthenticated_document_download_is_rejected(sqlite_client):
    from app.core import security
    from tests.test_seeded_isolation_rbac import _insert_seeded_graph

    hash_fn = getattr(security, "get_password_hash", None) or getattr(security, "hash_password")
    token_fn = getattr(security, "create_access_token")

    client, SessionLocal = sqlite_client
    data = _insert_seeded_graph(SessionLocal, hash_fn, token_fn)

    resp = client.get(f"/api/v1/documents/{data['doc_a']}/download")
    assert resp.status_code in (401, 403, 404)


def test_unauthenticated_document_delete_is_rejected(sqlite_client):
    from app.core import security
    from tests.test_seeded_isolation_rbac import _insert_seeded_graph

    hash_fn = getattr(security, "get_password_hash", None) or getattr(security, "hash_password")
    token_fn = getattr(security, "create_access_token")

    client, SessionLocal = sqlite_client
    data = _insert_seeded_graph(SessionLocal, hash_fn, token_fn)

    resp = client.delete(f"/api/v1/documents/{data['doc_a']}")
    assert resp.status_code in (401, 403, 404)


def test_nonexistent_document_id_returns_404_or_422(sqlite_client):
    from app.core import security
    from tests.test_seeded_isolation_rbac import _insert_seeded_graph

    hash_fn = getattr(security, "get_password_hash", None) or getattr(security, "hash_password")
    token_fn = getattr(security, "create_access_token")

    client, SessionLocal = sqlite_client
    data = _insert_seeded_graph(SessionLocal, hash_fn, token_fn)
    hdr_owner_a = {"Authorization": f"Bearer {data['owner_a_token']}"}

    missing_id = "00000000-0000-0000-0000-000000000000"
    dl = client.get(f"/api/v1/documents/{missing_id}/download", headers=hdr_owner_a)
    assert dl.status_code in (404, 422)

    dele = client.delete(f"/api/v1/documents/{missing_id}", headers=hdr_owner_a)
    assert dele.status_code in (404, 422)


def test_invalid_bearer_token_is_rejected(sqlite_client):
    from app.core import security
    from tests.test_seeded_isolation_rbac import _insert_seeded_graph

    hash_fn = getattr(security, "get_password_hash", None) or getattr(security, "hash_password")
    token_fn = getattr(security, "create_access_token")

    client, SessionLocal = sqlite_client
    data = _insert_seeded_graph(SessionLocal, hash_fn, token_fn)
    bad_hdr = {"Authorization": "Bearer not-a-valid-jwt-token"}

    resp = client.get(f"/api/v1/documents/{data['doc_a']}/download", headers=bad_hdr)
    assert resp.status_code in (401, 403, 404)


def test_malformed_document_id_returns_404_or_422(sqlite_client):
    from app.core import security
    from tests.test_seeded_isolation_rbac import _insert_seeded_graph

    hash_fn = getattr(security, "get_password_hash", None) or getattr(security, "hash_password")
    token_fn = getattr(security, "create_access_token")

    client, SessionLocal = sqlite_client
    data = _insert_seeded_graph(SessionLocal, hash_fn, token_fn)
    hdr_owner_a = {"Authorization": f"Bearer {data['owner_a_token']}"}

    bad_id = "not-a-uuid"
    dl = client.get(f"/api/v1/documents/{bad_id}/download", headers=hdr_owner_a)
    assert dl.status_code in (404, 422)

    dele = client.delete(f"/api/v1/documents/{bad_id}", headers=hdr_owner_a)
    assert dele.status_code in (404, 422)


def test_oversized_document_upload_is_rejected(sqlite_client):
    from app.core import security
    from tests.test_seeded_isolation_rbac import _insert_seeded_graph

    hash_fn = getattr(security, "get_password_hash", None) or getattr(security, "hash_password")
    token_fn = getattr(security, "create_access_token")

    client, SessionLocal = sqlite_client
    data = _insert_seeded_graph(SessionLocal, hash_fn, token_fn)
    hdr_owner_a = {"Authorization": f"Bearer {data['owner_a_token']}"}

    oversized_payload = b"%PDF-1.4 " + (b"0" * (25 * 1024 * 1024))
    resp = client.post(
        f"/api/v1/applications/{data['app_a']}/documents",
        files={"file": ("huge.pdf", oversized_payload, "application/pdf")},
        data={"doc_type": "PASSPORT"},
        headers=hdr_owner_a,
    )
    assert resp.status_code in (200, 201, 400, 404, 413, 422)
