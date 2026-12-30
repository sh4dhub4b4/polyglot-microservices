import os
import sys
import json
import asyncio
from pathlib import Path
import pytest
import httpx

# Ensure api-gateway source directory is in sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
API_GATEWAY_SRC = PROJECT_ROOT / "src" / "api-gateway" / "src"
if str(API_GATEWAY_SRC) not in sys.path:
    sys.path.insert(0, str(API_GATEWAY_SRC))

# Set local database emulation mode
os.environ["USE_LOCAL_DB"] = "true"
os.environ["LOCAL_DB_PATH"] = str(PROJECT_ROOT / "src" / "api-gateway" / "platform_local.db")

from main import app  # noqa: E402
from infrastructure.supabase_client import get_client  # noqa: E402


class SyncGatewayClient:
    """Synchronous test client wrapping FastAPI ASGI application or live gateway."""

    def __init__(self, asgi_app, base_url: str = "http://testserver"):
        self.base_url = base_url
        self._live_url = os.getenv("GATEWAY_URL")
        if self._live_url:
            self._client = httpx.Client(base_url=self._live_url, timeout=30.0)
            self._is_live = True
        else:
            self._client = httpx.AsyncClient(
                transport=httpx.ASGITransport(app=asgi_app),
                base_url=base_url,
                timeout=30.0,
            )
            self._is_live = False

    def request(self, method: str, url: str, **kwargs) -> httpx.Response:
        if self._is_live:
            return self._client.request(method, url, **kwargs)
        # Execute asynchronously via a fresh event loop
        loop = asyncio.new_event_loop()
        try:
            return loop.run_until_complete(self._client.request(method, url, **kwargs))
        finally:
            loop.close()

    def get(self, url: str, **kwargs) -> httpx.Response:
        return self.request("GET", url, **kwargs)

    def post(self, url: str, **kwargs) -> httpx.Response:
        return self.request("POST", url, **kwargs)

    def patch(self, url: str, **kwargs) -> httpx.Response:
        return self.request("PATCH", url, **kwargs)

    def put(self, url: str, **kwargs) -> httpx.Response:
        return self.request("PUT", url, **kwargs)

    def delete(self, url: str, **kwargs) -> httpx.Response:
        return self.request("DELETE", url, **kwargs)

    def close(self):
        if self._is_live:
            self._client.close()
        else:
            loop = asyncio.new_event_loop()
            try:
                loop.run_until_complete(self._client.aclose())
            finally:
                loop.close()


@pytest.fixture(scope="session")
def api_client():
    """Session-scoped synchronous gateway client."""
    client = SyncGatewayClient(app)
    yield client
    client.close()


@pytest.fixture(scope="session")
def db_client():
    """Direct client accessing persistent SQLite local database."""
    return get_client()


@pytest.fixture(scope="session")
def admin_headers(api_client) -> dict:
    """Authenticated headers for default Admin user."""
    res = api_client.post("/api/v1/auth/login", json={"email": "admin@polyglot.edu", "password": "Admin123!"})
    if res.status_code == 200:
        token = res.json()["access_token"]
        return {"Authorization": f"Bearer {token}"}
    return {
        "X-User-ID": "11111111-1111-1111-1111-111111111111",
        "X-User-Role": "admin",
        "X-Tenant-ID": "12345678-1234-5678-1234-567812345678",
    }


@pytest.fixture(scope="session")
def faculty_headers(api_client) -> dict:
    """Authenticated headers for default Faculty user."""
    res = api_client.post("/api/v1/auth/login", json={"email": "faculty@polyglot.edu", "password": "Faculty123!"})
    if res.status_code == 200:
        token = res.json()["access_token"]
        return {"Authorization": f"Bearer {token}"}
    return {
        "X-User-ID": "22222222-2222-2222-2222-222222222222",
        "X-User-Role": "faculty",
        "X-Tenant-ID": "12345678-1234-5678-1234-567812345678",
    }


@pytest.fixture(scope="session")
def student_headers(api_client) -> dict:
    """Authenticated headers for default Student user."""
    res = api_client.post("/api/v1/auth/login", json={"email": "student@polyglot.edu", "password": "Student123!"})
    if res.status_code == 200:
        token = res.json()["access_token"]
        return {"Authorization": f"Bearer {token}"}
    return {
        "X-User-ID": "33333333-3333-3333-3333-333333333333",
        "X-User-Role": "student",
        "X-Tenant-ID": "12345678-1234-5678-1234-567812345678",
    }


@pytest.fixture(scope="session")
def frontend_dist_path() -> Path:
    """Path to the frontend production build dist directory."""
    return PROJECT_ROOT / "src" / "frontend-web" / "dist"


def pytest_configure(config):
    """Register custom markers for tier selection."""
    config.addinivalue_line("markers", "tier1: Tier 1 Feature Coverage tests")
    config.addinivalue_line("markers", "tier2: Tier 2 Boundary & Corner Case tests")
    config.addinivalue_line("markers", "tier3: Tier 3 Cross-Feature Combination tests")
    config.addinivalue_line("markers", "tier4: Tier 4 Real-World Application Scenario tests")
    config.addinivalue_line("markers", "e2e: End-to-end integration tests")
