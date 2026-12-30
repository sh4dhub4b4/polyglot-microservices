import pytest
import httpx
from main import app
from use_cases.auth_service import create_access_token


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.fixture
async def client():
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app),
        base_url="http://test"
    ) as ac:
        yield ac


@pytest.fixture
def admin_token():
    return create_access_token(
        user_id="11111111-1111-1111-1111-111111111111",
        role="admin",
        tenant_id="12345678-1234-5678-1234-567812345678"
    )


@pytest.fixture
def student_token():
    return create_access_token(
        user_id="33333333-3333-3333-3333-333333333333",
        role="student",
        tenant_id="12345678-1234-5678-1234-567812345678"
    )


@pytest.mark.anyio
async def test_admin_can_list_audit_logs(client: httpx.AsyncClient, admin_token: str):
    res = await client.get(
        "/api/v1/academic/audit-logs",
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert res.status_code == 200
    data = res.json()
    assert isinstance(data, list)
    assert len(data) >= 1
    assert "action" in data[0]
    assert "tenant_id" in data[0]


@pytest.mark.anyio
async def test_student_forbidden_from_admin_audit_logs(client: httpx.AsyncClient, student_token: str):
    res = await client.get(
        "/api/v1/academic/audit-logs",
        headers={"Authorization": f"Bearer {student_token}"}
    )
    assert res.status_code == 403


@pytest.mark.anyio
async def test_record_and_retrieve_audit_event(client: httpx.AsyncClient, admin_token: str):
    # Record new event
    payload = {
        "action": "grade_override",
        "target_id": "sub-test-999",
        "metadata": {"old_score": 70, "new_score": 95, "reason": "Instructor correction"}
    }
    res = await client.post(
        "/api/v1/academic/audit-logs/events",
        json=payload,
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert res.status_code == 201
    assert res.json()["status"] == "recorded"

    # Query filtered audit logs
    query_res = await client.get(
        "/api/v1/academic/audit-logs?action=grade_override",
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert query_res.status_code == 200
    matched = [e for e in query_res.json() if e.get("target_id") == "sub-test-999"]
    assert len(matched) >= 1
    assert matched[0]["metadata"]["new_score"] == 95
