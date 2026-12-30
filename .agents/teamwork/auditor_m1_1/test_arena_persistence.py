import asyncio
import httpx
import sqlite3
import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path("src").resolve()))
from main import app

async def test_arena_db_write():
    conn = sqlite3.connect('platform_local.db')
    cursor = conn.cursor()

    # Check ctf-04 before deploy
    cursor.execute("SELECT data FROM ctf_challenges WHERE id = 'ctf-04'")
    d_before = json.loads(cursor.fetchone()[0])
    print("[1] Before deploy ctf-04:", d_before.get("target_status"), d_before.get("is_target_active"))

    cursor.execute("SELECT data FROM ctf_deployments")
    dep_before = [json.loads(r[0]) for r in cursor.fetchall() if json.loads(r[0]).get("challenge_id") == "ctf-04"]
    print("[1] Deployments count for ctf-04 before:", len(dep_before))

    # Call deploy endpoint via HTTP client
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        res = await client.post("/api/v1/arena/challenges/ctf-04/deploy")
        print("[2] POST /deploy status:", res.status_code, res.json())

    # Check ctf-04 in database after deploy
    cursor.execute("SELECT data FROM ctf_challenges WHERE id = 'ctf-04'")
    d_after = json.loads(cursor.fetchone()[0])
    print("[3] After deploy ctf-04:", d_after.get("target_status"), d_after.get("is_target_active"), d_after.get("port"))

    cursor.execute("SELECT data FROM ctf_deployments")
    dep_after = [json.loads(r[0]) for r in cursor.fetchall() if json.loads(r[0]).get("challenge_id") == "ctf-04"]
    print("[3] Deployments count for ctf-04 after:", len(dep_after))

    # Call submit flag endpoint with wrong flag
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        res_fail = await client.post("/api/v1/arena/challenges/ctf-04/submit-flag", json={"flag": "ACE{WRONG_FLAG}"})
        print("[4] POST /submit-flag (wrong) status:", res_fail.status_code, res_fail.json())

    cursor.execute("SELECT data FROM ctf_submissions")
    subs_after_fail = [json.loads(r[0]) for r in cursor.fetchall() if json.loads(r[0]).get("challenge_id") == "ctf-04"]
    print("[4] Submissions count after fail:", len(subs_after_fail))

    # Call submit flag endpoint with correct flag
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        res_ok = await client.post("/api/v1/arena/challenges/ctf-04/submit-flag", json={"flag": "ACE{POLYGLOT_SIEVE_OOM_BYPASS}"})
        print("[5] POST /submit-flag (correct) status:", res_ok.status_code, res_ok.json())

    # Check ctf-04 is_solved in DB
    cursor.execute("SELECT data FROM ctf_challenges WHERE id = 'ctf-04'")
    d_solved = json.loads(cursor.fetchone()[0])
    print("[6] After correct submit ctf-04 solved:", d_solved.get("is_solved"), "solved_count:", d_solved.get("solved_count"))

    # Terminate deployment
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        res_term = await client.post("/api/v1/arena/challenges/ctf-04/terminate")
        print("[7] POST /terminate status:", res_term.status_code)

    cursor.execute("SELECT data FROM ctf_challenges WHERE id = 'ctf-04'")
    d_term = json.loads(cursor.fetchone()[0])
    print("[8] After terminate ctf-04:", d_term.get("target_status"), d_term.get("is_target_active"))

asyncio.run(test_arena_db_write())
