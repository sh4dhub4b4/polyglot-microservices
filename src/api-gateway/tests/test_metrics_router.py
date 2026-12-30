import pytest
import httpx
from main import app
from presentation.metrics_router import (
    pod_spawns_total,
    available_sandboxes,
    grader_duration_seconds,
    exam_blur_strikes_total,
    active_ws_connections,
    tenant_credits_remaining
)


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


@pytest.mark.anyio
async def test_metrics_endpoint_scrapes_successfully(client: httpx.AsyncClient):
    response = await client.get("/metrics")
    assert response.status_code == 200
    assert "polyglot_pod_spawns_total" in response.text
    assert "polyglot_available_pods" in response.text
    assert "polyglot_grader_duration_seconds" in response.text
    assert "polyglot_exam_blur_strikes_total" in response.text


@pytest.mark.anyio
async def test_metrics_increment_and_scrape(client: httpx.AsyncClient):
    # Increment metrics
    pod_spawns_total.labels(course_code="CS4101", env_type="cpp").inc()
    available_sandboxes.labels(namespace="eci-sandboxes").set(12)
    grader_duration_seconds.labels(language="python", status="passed").observe(0.125)
    exam_blur_strikes_total.labels(exam_id="exam-midterm-2026", tenant_id="MIT-EECS").inc(3)
    active_ws_connections.labels(tenant_id="MIT-EECS").set(42)
    tenant_credits_remaining.labels(tenant_id="MIT-EECS").set(8450.0)

    # Scrape
    res = await client.get("/metrics")
    assert res.status_code == 200
    body = res.text
    assert 'polyglot_pod_spawns_total{course_code="CS4101",env_type="cpp"} 1.0' in body
    assert 'polyglot_available_pods{namespace="eci-sandboxes"} 12.0' in body
    assert 'polyglot_exam_blur_strikes_total{exam_id="exam-midterm-2026",tenant_id="MIT-EECS"} 3.0' in body
    assert 'polyglot_active_ws_connections{tenant_id="MIT-EECS"} 42.0' in body
    assert 'polyglot_tenant_credits_remaining{tenant_id="MIT-EECS"} 8450.0' in body
