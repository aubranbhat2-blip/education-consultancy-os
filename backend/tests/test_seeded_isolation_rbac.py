import json
from uuid import uuid4
from sqlalchemy import text


def _insert_seeded_graph(SessionLocal, hash_password, create_token):
    tenant_a = str(uuid4())
    tenant_b = str(uuid4())
    owner_a = str(uuid4())
    reviewer_a = str(uuid4())
    owner_b = str(uuid4())
    lead_a = str(uuid4())
    app_a = str(uuid4())
    doc_a = str(uuid4())

    pw_hash = hash_password("StrongPassword123!")
    branding = json.dumps({"theme": "default"})

    with SessionLocal() as db:
        db.execute(
            text(
                "INSERT INTO tenants (id, name, slug, status, currency, timezone, branding_json) "
                "VALUES (:id, :name, :slug, :status, :currency, :timezone, :branding_json)"
            ),
            [
                {
                    "id": tenant_a,
                    "name": "Valley Study",
                    "slug": f"valley-{tenant_a[:8]}",
                    "status": "ACTIVE",
                    "currency": "USD",
                    "timezone": "UTC",
                    "branding_json": branding,
                },
                {
                    "id": tenant_b,
                    "name": "Peak Abroad",
                    "slug": f"peak-{tenant_b[:8]}",
                    "status": "ACTIVE",
                    "currency": "USD",
                    "timezone": "UTC",
                    "branding_json": branding,
                },
            ],
        )
        db.execute(
            text(
                "INSERT INTO users (id, tenant_id, email, password_hash, role, is_active) "
                "VALUES (:id, :tenant_id, :email, :password_hash, :role, 1)"
            ),
            [
                {"id": owner_a, "tenant_id": tenant_a, "email": f"oa-{owner_a[:6]}@ex.com", "password_hash": pw_hash, "role": "owner"},
                {"id": reviewer_a, "tenant_id": tenant_a, "email": f"ra-{reviewer_a[:6]}@ex.com", "password_hash": pw_hash, "role": "reviewer"},
                {"id": owner_b, "tenant_id": tenant_b, "email": f"ob-{owner_b[:6]}@ex.com", "password_hash": pw_hash, "role": "owner"},
            ],
        )
        db.execute(
            text(
                "INSERT INTO leads (id, tenant_id, assigned_to, full_name, email, stage) "
                "VALUES (:id, :tenant_id, :assigned_to, 'Aarav Test', 'aarav@ex.com', 'NEW')"
            ),
            {"id": lead_a, "tenant_id": tenant_a, "assigned_to": owner_a},
        )
        db.execute(
            text(
                "INSERT INTO applications (id, tenant_id, lead_id, university, program, country, intake, status) "
                "VALUES (:id, :tenant_id, :lead_id, 'TU Munich', 'CS', 'Germany', 'Fall 2027', 'DRAFT')"
            ),
            {"id": app_a, "tenant_id": tenant_a, "lead_id": lead_a},
        )
        db.execute(
            text(
                "INSERT INTO documents (id, tenant_id, application_id, doc_type, file_name, file_url, mime_type, file_size_bytes, status) "
                "VALUES (:id, :tenant_id, :application_id, 'PASSPORT', 'passport.pdf', 'storage/missing.pdf', 'application/pdf', 44, 'UPLOADED')"
            ),
            {"id": doc_a, "tenant_id": tenant_a, "application_id": app_a},
        )
        db.commit()

    return {
        "owner_a_token": create_token({"sub": owner_a, "tenant_id": tenant_a, "role": "owner"}),
        "reviewer_a_token": create_token({"sub": reviewer_a, "tenant_id": tenant_a, "role": "reviewer"}),
        "owner_b_token": create_token({"sub": owner_b, "tenant_id": tenant_b, "role": "owner"}),
        "lead_a": lead_a,
        "app_a": app_a,
        "doc_a": doc_a,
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
