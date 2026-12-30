import pytest
import httpx
from main import app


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
async def test_list_challenges(client: httpx.AsyncClient):
    response = await client.get("/api/v1/arena/challenges")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 10

    first = data[0]
    # Verify dual camelCase / snake_case contract
    assert "id" in first
    assert "title" in first
    assert "category" in first
    assert "points" in first
    assert "difficulty" in first
    assert "description" in first
    assert "solved_count" in first
    assert "solvedCount" in first
    assert "is_target_active" in first
    assert "isTargetActive" in first
    assert "is_solved" in first
    assert "isSolved" in first
    assert first["solved_count"] == first["solvedCount"]


@pytest.mark.anyio
async def test_filter_challenges_by_category(client: httpx.AsyncClient):
    # Test uppercase category
    res_pwn = await client.get("/api/v1/arena/challenges?category=PWN")
    assert res_pwn.status_code == 200
    pwn_data = res_pwn.json()
    assert len(pwn_data) >= 2
    assert all(c["category"] == "PWN" for c in pwn_data)

    # Test lowercase category (case-insensitive)
    res_algo = await client.get("/api/v1/arena/challenges?category=algo")
    assert res_algo.status_code == 200
    algo_data = res_algo.json()
    assert len(algo_data) >= 2
    assert all(c["category"] == "ALGO" for c in algo_data)

    # Test crypto category
    res_crypto = await client.get("/api/v1/arena/challenges?category=crypto")
    assert res_crypto.status_code == 200
    crypto_data = res_crypto.json()
    assert len(crypto_data) >= 2
    assert all(c["category"] == "CRYPTO" for c in crypto_data)


@pytest.mark.anyio
async def test_filter_challenges_by_difficulty(client: httpx.AsyncClient):
    res_easy = await client.get("/api/v1/arena/challenges?difficulty=Easy")
    assert res_easy.status_code == 200
    easy_data = res_easy.json()
    assert len(easy_data) >= 3
    assert all(c["difficulty"].lower() == "easy" for c in easy_data)


@pytest.mark.anyio
async def test_get_single_challenge(client: httpx.AsyncClient):
    res = await client.get("/api/v1/arena/challenges/ctf-01")
    assert res.status_code == 200
    data = res.json()
    assert data["id"] == "ctf-01"
    assert "Buffer Overflow 101" in data["title"]
    assert data["category"] == "PWN"
    assert data["points"] == 150

    # Non-existent challenge returns 404
    res_404 = await client.get("/api/v1/arena/challenges/ctf-nonexistent-99")
    assert res_404.status_code == 404


@pytest.mark.anyio
async def test_deploy_and_terminate_target(client: httpx.AsyncClient):
    # Deploy target
    res_dep = await client.post("/api/v1/arena/challenges/ctf-01/deploy")
    assert res_dep.status_code == 200
    dep_data = res_dep.json()
    assert dep_data["challenge_id"] == "ctf-01"
    assert dep_data["status"] == "active"
    assert dep_data["port"] == 9001
    assert "tcp://sandbox.ace.internal" in dep_data["endpoint"]
    assert dep_data["ttl_seconds"] == 3600

    # Verify challenge now has is_target_active=True
    res_chal = await client.get("/api/v1/arena/challenges/ctf-01")
    assert res_chal.status_code == 200
    assert res_chal.json()["is_target_active"] is True
    assert res_chal.json()["isTargetActive"] is True

    # Terminate target
    res_term = await client.post("/api/v1/arena/challenges/ctf-01/terminate")
    assert res_term.status_code == 200
    term_data = res_term.json()
    assert term_data["status"] == "terminated"

    # Verify challenge is now idle
    res_chal_after = await client.get("/api/v1/arena/challenges/ctf-01")
    assert res_chal_after.status_code == 200
    assert res_chal_after.json()["is_target_active"] is False
    assert res_chal_after.json()["isTargetActive"] is False


@pytest.mark.anyio
async def test_submit_flag_invalid_format(client: httpx.AsyncClient):
    res = await client.post(
        "/api/v1/arena/challenges/ctf-01/submit-flag",
        json={"flag": "plain_text_flag_without_prefix"}
    )
    assert res.status_code == 200
    data = res.json()
    assert data["valid"] is False
    assert data["points_awarded"] == 0
    assert "Invalid flag format" in data["message"]


@pytest.mark.anyio
async def test_submit_flag_incorrect(client: httpx.AsyncClient):
    res = await client.post(
        "/api/v1/arena/challenges/ctf-01/submit-flag",
        json={"flag": "ACE{WRONG_INCORRECT_FLAG_VALUE}"}
    )
    assert res.status_code == 200
    data = res.json()
    assert data["valid"] is False
    assert data["points_awarded"] == 0
    assert "Incorrect flag" in data["message"]


@pytest.mark.anyio
async def test_submit_flag_correct(client: httpx.AsyncClient):
    from presentation.arena_router import get_client
    local_client = get_client()
    local_client.table("ctf_challenges").update({"is_solved": False, "isSolved": False}).eq("id", "ctf-01").execute()
    with local_client.get_connection() as conn:
        conn.cursor().execute("DELETE FROM ctf_submissions")
        conn.commit()

    res = await client.post(
        "/api/v1/arena/challenges/ctf-01/submit-flag",
        json={"flag": "ACE{STACK_SMASHED_2026}"}
    )
    assert res.status_code == 200
    data = res.json()
    assert data["valid"] is True
    assert data["points_awarded"] == 150
    assert data["new_total"] == 1600
    assert "Flag captured successfully" in data["message"]

    # Verify challenge marked as solved
    res_chal = await client.get("/api/v1/arena/challenges/ctf-01")
    assert res_chal.status_code == 200
    assert res_chal.json()["is_solved"] is True
    assert res_chal.json()["isSolved"] is True


@pytest.mark.anyio
async def test_get_scoreboard(client: httpx.AsyncClient):
    res = await client.get("/api/v1/arena/scoreboard")
    assert res.status_code == 200
    data = res.json()
    assert len(data) >= 7

    # Validate ordering by points descending
    points_list = [t["points"] for t in data]
    assert points_list == sorted(points_list, reverse=True)

    leader = data[0]
    assert leader["rank"] == 1
    assert "ByteKnights" in leader["team"]
    assert leader["points"] == 1450
    assert "points_delta" in leader
    assert "trend" in leader
    assert "rank_shift" in leader
    assert "solved_categories" in leader
    assert len(leader["category_badges"]) > 0


@pytest.mark.anyio
async def test_scoreboard_category_filtering(client: httpx.AsyncClient):
    res = await client.get("/api/v1/arena/scoreboard?category=REVERSE")
    assert res.status_code == 200
    data = res.json()
    assert len(data) >= 2
    for team in data:
        assert "REVERSE" in [c.upper() for c in team["solved_categories"]]


@pytest.mark.anyio
async def test_get_seminar_slides(client: httpx.AsyncClient):
    res = await client.get("/api/v1/arena/seminar/slides")
    assert res.status_code == 200
    slides = res.json()
    assert len(slides) == 5
    first = slides[0]
    assert first["slide_index"] == 1
    assert "Polyglot Architecture" in first["title"]
    assert first["code_snippet"] is not None
