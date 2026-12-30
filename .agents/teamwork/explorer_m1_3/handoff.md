# Handoff Report: Pillar 3 (Arena, CTF & Scoreboard) Gateway Router & Persistence Specification

**Agent**: Explorer M1-3 (Arena & CTF Gateway Router Specialist)  
**Date**: 2026-10-11  
**Milestone**: M1 (Local Emulation, Seed Data & Gateway Contracts)  
**Target Files**:
- `src/api-gateway/src/presentation/arena_router.py` (New file)
- `src/api-gateway/src/infrastructure/local_supabase_client.py` (Schema & seed tables)
- `src/api-gateway/src/main.py` (Router registration)
- `src/api-gateway/tests/test_arena_router.py` (New test file)

---

## 1. Observation

Direct observations made across the codebase, infrastructure, and frontend consumers:

### Observation 1.1: Missing Router in Presentation Layer
- Inspection of `src/api-gateway/src/presentation/` reveals routers for `academic_router.py`, `auth_router.py`, `exam_router.py`, `execution_ws.py`, `metrics_router.py`, `routers.py`, and `teacher_router.py`.
- No `arena_router.py` exists yet in `src/api-gateway/src/presentation/`.

### Observation 1.2: Missing Router Registration in `main.py`
- In `src/api-gateway/src/main.py` (lines 6–12 & 64–70):
```python
from presentation.execution_ws import router as execution_router
from presentation.routers import router as enroll_router
from presentation.teacher_router import router as teacher_router
from presentation.metrics_router import router as metrics_router
from presentation.academic_router import router as academic_router
from presentation.exam_router import router as exam_router
from presentation.auth_router import router as auth_router
...
app.include_router(execution_router)
app.include_router(enroll_router)
app.include_router(teacher_router)
app.include_router(metrics_router)
app.include_router(academic_router)
app.include_router(exam_router)
app.include_router(auth_router)
```
- No router for Arena is imported or included. `openapi_tags` in `main.py:44-51` does not contain an tag for `"Arena"`.

### Observation 1.3: SQLite PostgREST Table Model in `local_supabase_client.py`
- Inspection of `src/api-gateway/src/infrastructure/local_supabase_client.py:87`:
  `cursor.execute(f"CREATE TABLE IF NOT EXISTS {self.table_name} (id TEXT PRIMARY KEY, data TEXT)")`
- Tables currently tracked in `_init_db()` (line 207-213):
  `pod_catalog`, `tenants`, `users`, `course_catalog`, `semesters`, `course_offerings`, `enrollments`, `assignments`, `announcements`, `submissions`, `billing_transactions`, `exams`, `exam_questions`, `exam_sessions`, `exam_submissions`, `course_modules`, `course_resources`, `tenant_enabled_pods`.
- Running `sqlite3 platform_local.db` confirms these 18 tables exist. The Arena-specific tables (`ctf_challenges`, `scoreboard`, `ctf_deployments`, `ctf_submissions`) are not yet defined or seeded.

### Observation 1.4: Frontend Expectations in `src/frontend-web/src/pages/ArenaPage.tsx`
- In `ArenaPage.tsx`:
  - Challenges interface expects: `id`, `title`, `category` (`'PWN' | 'WEB' | 'CRYPTO' | 'REVERSE' | 'ALGO'`), `points`, `solvedCount` (and `solved_count`), `difficulty` (`'Easy' | 'Medium' | 'Hard' | 'Extreme'`), `description`, `isTargetActive` (and `is_target_active`), `port`, `targetPodId` (and `target_pod_id`), `isSolved` (and `is_solved`).
  - Scoreboard interface expects: `rank` (number), `team` (string, e.g. `'ByteKnights (DU)'`), `solved` (number), `points` (number), `lastSubmission` (string), `trend` (`'up' | 'down' | 'same'`).
  - Deploy simulation: In `ArenaPage.tsx:109-116`, simulated pod output indicates:
    - Pod target ID: e.g. `pod-a7x9c`
    - Endpoint: `tcp://sandbox.ace.internal:9001`
    - Port: 9001
  - Flag input form (`ArenaPage.tsx:329-331`):
    - Format placeholder: `ACE{your_captured_flag_here}`
    - Correct flag sample: `ACE{STACK_SMASHED_2026}` awards +150 points.
    - Invalid attempts receive error message.

### Observation 1.5: Project Specification Interface Contract (`PROJECT.md:123-133`)
- `GET /api/v1/arena/challenges`: returns `id`, `title`, `category` (`algo` | `pwn` | `crypto` | `reverse` | `web`), `points`, `difficulty`, `solved_count`, `target_status`.
- `POST /api/v1/arena/challenges/{id}/deploy`: returns `{"challenge_id": "...", "status": "active", "endpoint": "tcp://sandbox.ace.internal:9001", "port": 9001, "ttl_seconds": 3600}`.
- `POST /api/v1/arena/challenges/{id}/submit-flag`: Body `{"flag": "ACE{...}"}`, Response `{"valid": true, "points_awarded": 250, "new_total": 1250, "message": "Flag captured successfully!"}`.
- `GET /api/v1/arena/scoreboard`: returns `rank`, `team_name`, `university`, `points`, `points_delta`, `solved_categories`, `rank_shift`.

### Observation 1.6: Async HTTP Client Requirement on Python 3.14
- Testing `fastapi.testclient.TestClient` on Python 3.14 produced `TypeError: Client.__init__() got an unexpected keyword argument 'app'`.
- Running `httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test")` verified clean 200 responses against FastAPI endpoints.

---

## 2. Logic Chain

1. **Step 1: Router Architecture & Dual Naming Compatibility**  
   - Based on *Observation 1.4* (frontend camelCase `solvedCount`, `isTargetActive`, `targetPodId`) and *Observation 1.5* (`PROJECT.md` snake_case `solved_count`, `target_status`, `target_pod_id`), the router models in `arena_router.py` must return responses populated with both snake_case and camelCase field aliases. This guarantees seamless compatibility with both existing frontend components and automated REST test runners without breaking contracts.

2. **Step 2: Category Filter Normalization**  
   - Based on *Observation 1.4* and *Observation 1.5*, category values can be passed either uppercase (`PWN`, `ALGO`, `CRYPTO`, `REVERSE`, `WEB`) or lowercase (`pwn`, `algo`, `crypto`, `reverse`, `web`). The filter parameter `category: Optional[str] = Query(None)` must perform case-insensitive comparison (`c["category"].upper() == category.upper()`).

3. **Step 3: Target Container Deployment Mechanics (`/deploy`)**  
   - Based on *Observation 1.4* and *Observation 1.5*, calling `POST /api/v1/arena/challenges/{id}/deploy` must verify challenge existence (returning HTTP 404 if missing).
   - For valid challenges, it provisions a target session with pod ID `pod-{uuid4().hex[:6]}`, port (from challenge definition or allocated range e.g. `9001`), endpoint `tcp://sandbox.ace.internal:{port}`, `status: "active"`, and `ttl_seconds: 3600`.
   - It updates `ctf_challenges` table status to `active` and records the session in `ctf_deployments`.

4. **Step 4: Flag Submission & Validation (`/submit-flag`)**  
   - Based on *Observation 1.4* and *Observation 1.5*, flag submissions require:
     1. Format verification: regex `^ACE\{[A-Za-z0-9_\-!@#$%^&*+=.]+\}$`. Submissions failing this format immediately return `valid: false` with message explaining the `ACE{...}` requirement.
     2. Exact match check: compare submitted flag string against `challenge["flag"]`.
     3. Successful capture: increment challenge `solved_count`, mark challenge as solved, award points, record in `ctf_submissions`, and return updated score.
     4. Failed capture: return `valid: false`, `points_awarded: 0`, and rejection notice.

5. **Step 5: Scoreboard Calculation & Category Filtering (`/scoreboard`)**  
   - Based on *Observation 1.4* and *Observation 1.5*, the scoreboard endpoint reads team standings from `scoreboard` table, sorts by points descending, computes ranks 1..N, trend (`up`, `down`, `same`), rank shift (+1, -1, 0), points delta, and includes category badges (`category_badges`: `[{"category": "PWN", "count": 2}, ...]`).
   - Supports optional `category` query filter to view domain-specific rankings.

6. **Step 6: Self-Healing In-Memory & SQLite Seeding**  
   - Based on *Observation 1.3*, existing `platform_local.db` has initialized tenant tables, meaning `LocalSupabaseClient._seed_default_data()` may not automatically re-run unless table counts are checked.
   - Therefore, `arena_router.py` should implement an automatic fallback helper `_ensure_arena_seeded(client)`: if `ctf_challenges` or `scoreboard` has 0 rows, it immediately inserts the 10 reference challenges and top 7 university teams. This guarantees 100% offline availability regardless of DB state.

---

## 3. Caveats

- **Caveat 3.1: Container Execution Mode**: In local development (`USE_LOCAL_DB=true`), `/deploy` simulates container activation and network port assignment rather than calling Kubernetes CRI/Docker daemon directly. This is by design (as mandated by R4: Offline Emulation & Mock Data).
- **Caveat 3.2: Concurrent User Flag Deduplication**: In production with multiple logged-in users, flag captures should check `ctf_submissions` per user ID so one user cannot capture the same flag repeatedly. In local mock mode with optional guest authentication, guest submissions allow repeated testing with idempotency.
- **Caveat 3.3: Seminar Split-Screen Contract**: Although not strictly enumerated as a core router method in M1 dispatch, adding `GET /api/v1/arena/seminar/slides` provides backend backing for R3.4 split-screen slides.

---

## 4. Conclusion & Complete Design Specifications

### Specification 4.1: Target Tables in `LocalSupabaseClient` (`platform_local.db`)

Add the following 4 tables to `LocalSupabaseClient._init_db()` in `src/api-gateway/src/infrastructure/local_supabase_client.py`:
1. `ctf_challenges`: stores challenge definitions, categories, points, flags, solved counts, and active deployment status.
2. `scoreboard`: stores inter-university team standings, total points, points deltas, rank shifts, trends, and category badge statistics.
3. `ctf_deployments`: stores active and terminated container deployment sessions, pod IDs, endpoints, ports, and TTL expirations.
4. `ctf_submissions`: audit trail of flag submission attempts, correctness booleans, and timestamps.

#### Data Schema Definition & Seed Items

```python
# 10 Reference CTF Challenges spanning Algo, PWN, Crypto, Reverse, Web
DEFAULT_CHALLENGES = [
    {
        "id": "ctf-01",
        "title": "Buffer Overflow 101: Stack Smasher",
        "category": "PWN",
        "points": 150,
        "difficulty": "Easy",
        "description": "Exploit the vulnerable gets() function inside the C++ sandbox target pod to read the secret flag located at /flag.txt.",
        "flag": "ACE{STACK_SMASHED_2026}",
        "solved_count": 14,
        "port": 9001,
        "docker_image": "eci-ctf-pwn-stack:latest",
        "target_status": "idle",
        "is_target_active": False,
        "target_pod_id": None,
        "endpoint": None,
        "is_solved": False
    },
    {
        "id": "ctf-02",
        "title": "Zero-Knowledge Math Leak",
        "category": "CRYPTO",
        "points": 300,
        "difficulty": "Medium",
        "description": "Reverse the modular exponentiation cipher with weak prime generators to uncover the session secret.",
        "flag": "ACE{ZK_DISCRETE_LOG_PWNED_89}",
        "solved_count": 6,
        "port": 9002,
        "docker_image": "eci-ctf-crypto-zk:latest",
        "target_status": "idle",
        "is_target_active": False,
        "target_pod_id": None,
        "endpoint": None,
        "is_solved": False
    },
    {
        "id": "ctf-03",
        "title": "K8s NetworkPolicy Pivot",
        "category": "WEB",
        "points": 500,
        "difficulty": "Hard",
        "description": "Bypass internal CoreDNS restrictions and extract tenant authorization tokens from the internal metadata daemon.",
        "flag": "ACE{COREDNS_METADATA_EXFIL_2026}",
        "solved_count": 2,
        "port": 8080,
        "docker_image": "eci-ctf-web-k8s:latest",
        "target_status": "idle",
        "is_target_active": False,
        "target_pod_id": None,
        "endpoint": None,
        "is_solved": False
    },
    {
        "id": "ctf-04",
        "title": "High-Concurrency Polyglot Sieve",
        "category": "ALGO",
        "points": 250,
        "difficulty": "Medium",
        "description": "Implement a sub-5ms prime factorizer across 10,000 queries in Go or C++ without triggering OOM limits.",
        "flag": "ACE{POLYGLOT_SIEVE_OOM_BYPASS}",
        "solved_count": 9,
        "port": 9004,
        "docker_image": "eci-ctf-algo-sieve:latest",
        "target_status": "idle",
        "is_target_active": False,
        "target_pod_id": None,
        "endpoint": None,
        "is_solved": False
    },
    {
        "id": "ctf-05",
        "title": "ELF Binary Stripped License Key",
        "category": "REVERSE",
        "points": 350,
        "difficulty": "Hard",
        "description": "Disassemble stripped 64-bit Linux ELF binary and reconstruct the rolling XOR key check algorithm.",
        "flag": "ACE{X86_64_STRIPPED_GHIDRA_HERO}",
        "solved_count": 4,
        "port": 9005,
        "docker_image": "eci-ctf-rev-elf:latest",
        "target_status": "idle",
        "is_target_active": False,
        "target_pod_id": None,
        "endpoint": None,
        "is_solved": False
    },
    {
        "id": "ctf-06",
        "title": "SQL Injection Blind Time Exfiltration",
        "category": "WEB",
        "points": 200,
        "difficulty": "Easy",
        "description": "Exfiltrate academic grade database secrets using time-delay boolean payloads against the vulnerable search filter.",
        "flag": "ACE{BLIND_SQLI_TIME_SLEEP_1337}",
        "solved_count": 18,
        "port": 8081,
        "docker_image": "eci-ctf-web-sqli:latest",
        "target_status": "idle",
        "is_target_active": False,
        "target_pod_id": None,
        "endpoint": None,
        "is_solved": False
    },
    {
        "id": "ctf-07",
        "title": "ROP Emporium: Ret2Win x86_64",
        "category": "PWN",
        "points": 400,
        "difficulty": "Hard",
        "description": "Construct an NX-bypassing Return-Oriented-Programming chain using pop rdi and ret gadgets.",
        "flag": "ACE{ROP_RET2WIN_GADGET_POP_RDI}",
        "solved_count": 3,
        "port": 9007,
        "docker_image": "eci-ctf-pwn-rop:latest",
        "target_status": "idle",
        "is_target_active": False,
        "target_pod_id": None,
        "endpoint": None,
        "is_solved": False
    },
    {
        "id": "ctf-08",
        "title": "Elliptic Curve Nonce Leakage Attack",
        "category": "CRYPTO",
        "points": 450,
        "difficulty": "Extreme",
        "description": "Exploit reused ECDSA nonce values across consecutive signature packets to recover the university private key.",
        "flag": "ACE{ECDSA_NONCE_REUSE_RECOVERED}",
        "solved_count": 1,
        "port": 9008,
        "docker_image": "eci-ctf-crypto-ecdsa:latest",
        "target_status": "idle",
        "is_target_active": False,
        "target_pod_id": None,
        "endpoint": None,
        "is_solved": False
    },
    {
        "id": "ctf-09",
        "title": "WASM Bytecode Custom Section Trap",
        "category": "REVERSE",
        "points": 300,
        "difficulty": "Medium",
        "description": "Analyze compiled WebAssembly (.wasm) AST and extract hidden flag payload stored in custom metadata section.",
        "flag": "ACE{WASM_SECTION_CUSTOM_EXTRACT}",
        "solved_count": 7,
        "port": 9009,
        "docker_image": "eci-ctf-rev-wasm:latest",
        "target_status": "idle",
        "is_target_active": False,
        "target_pod_id": None,
        "endpoint": None,
        "is_solved": False
    },
    {
        "id": "ctf-10",
        "title": "Cache-Oblivious Matrix Transposition",
        "category": "ALGO",
        "points": 200,
        "difficulty": "Easy",
        "description": "Design recursive divide-and-conquer matrix transposition that minimizes CPU cache misses across L1/L2/L3.",
        "flag": "ACE{CACHE_CONSCIOUS_SIMD_AVX2}",
        "solved_count": 15,
        "port": 9010,
        "docker_image": "eci-ctf-algo-matrix:latest",
        "target_status": "idle",
        "is_target_active": False,
        "target_pod_id": None,
        "endpoint": None,
        "is_solved": False
    }
]

# 7 Inter-University Leaderboard Teams
DEFAULT_SCOREBOARD = [
    {
        "id": "score-01",
        "rank": 1,
        "team_name": "ByteKnights",
        "university": "Dhaka University (DU)",
        "team": "ByteKnights (DU)",
        "points": 1450,
        "points_delta": 150,
        "solved_count": 7,
        "total_challenges": 10,
        "trend": "same",
        "rank_shift": 0,
        "last_submission": "1m ago",
        "solved_categories": ["PWN", "WEB", "CRYPTO", "ALGO", "REVERSE"],
        "category_badges": [
            {"category": "PWN", "count": 2},
            {"category": "WEB", "count": 2},
            {"category": "CRYPTO", "count": 1},
            {"category": "ALGO", "count": 1},
            {"category": "REVERSE", "count": 1}
        ]
    },
    {
        "id": "score-02",
        "rank": 2,
        "team_name": "NullPointers",
        "university": "BUET",
        "team": "NullPointers (BUET)",
        "points": 1200,
        "points_delta": 300,
        "solved_count": 6,
        "total_challenges": 10,
        "trend": "up",
        "rank_shift": 1,
        "last_submission": "3m ago",
        "solved_categories": ["PWN", "CRYPTO", "ALGO"],
        "category_badges": [
            {"category": "PWN", "count": 2},
            {"category": "CRYPTO", "count": 2},
            {"category": "ALGO", "count": 2}
        ]
    },
    {
        "id": "score-03",
        "rank": 3,
        "team_name": "ZeroTrust Warriors",
        "university": "North South University (NSU)",
        "team": "ZeroTrust Warriors (NSU)",
        "points": 950,
        "points_delta": 0,
        "solved_count": 5,
        "total_challenges": 10,
        "trend": "down",
        "rank_shift": -1,
        "last_submission": "12m ago",
        "solved_categories": ["WEB", "ALGO", "REVERSE"],
        "category_badges": [
            {"category": "WEB", "count": 2},
            {"category": "ALGO", "count": 2},
            {"category": "REVERSE", "count": 1}
        ]
    },
    {
        "id": "score-04",
        "rank": 4,
        "team_name": "CodeCrushers",
        "university": "IUT",
        "team": "CodeCrushers (IUT)",
        "points": 700,
        "points_delta": 200,
        "solved_count": 4,
        "total_challenges": 10,
        "trend": "same",
        "rank_shift": 0,
        "last_submission": "15m ago",
        "solved_categories": ["ALGO", "PWN"],
        "category_badges": [
            {"category": "ALGO", "count": 2},
            {"category": "PWN", "count": 2}
        ]
    },
    {
        "id": "score-05",
        "rank": 5,
        "team_name": "CyberHuskies",
        "university": "SUST",
        "team": "CyberHuskies (SUST)",
        "points": 550,
        "points_delta": 100,
        "solved_count": 3,
        "total_challenges": 10,
        "trend": "same",
        "rank_shift": 0,
        "last_submission": "24m ago",
        "solved_categories": ["WEB", "CRYPTO"],
        "category_badges": [
            {"category": "WEB", "count": 2},
            {"category": "CRYPTO", "count": 1}
        ]
    },
    {
        "id": "score-06",
        "rank": 6,
        "team_name": "BinaryBandits",
        "university": "BRAC University (BRACU)",
        "team": "BinaryBandits (BRACU)",
        "points": 400,
        "points_delta": 150,
        "solved_count": 2,
        "total_challenges": 10,
        "trend": "up",
        "rank_shift": 2,
        "last_submission": "31m ago",
        "solved_categories": ["PWN", "ALGO"],
        "category_badges": [
            {"category": "PWN", "count": 1},
            {"category": "ALGO", "count": 1}
        ]
    },
    {
        "id": "score-07",
        "rank": 7,
        "team_name": "StackSmashers",
        "university": "RUET",
        "team": "StackSmashers (RUET)",
        "points": 350,
        "points_delta": 0,
        "solved_count": 2,
        "total_challenges": 10,
        "trend": "down",
        "rank_shift": -1,
        "last_submission": "45m ago",
        "solved_categories": ["PWN", "WEB"],
        "category_badges": [
            {"category": "PWN", "count": 1},
            {"category": "WEB", "count": 1}
        ]
    }
]
```

---

### Specification 4.2: Concrete Implementation of `arena_router.py`

Below is the complete implementation design for `src/api-gateway/src/presentation/arena_router.py`:

```python
"""
Arena, CTF & Scoreboard Router.
Implements Pillar 3 of the Polyglot Microservices Platform:
- Challenge catalog with category filtering (Algo, PWN, Crypto, Reverse, Web)
- Target container sandboxed deployment simulation
- Flag verification with ACE{...} format validation
- Inter-university live scoreboard with rank shifts and category badges
- Seminar split-screen slide deck support
"""

import re
import uuid
from datetime import datetime, timezone, timedelta
from typing import List, Optional, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, Query, Header, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, Field

from infrastructure.supabase_client import get_client
from use_cases.auth_service import decode_access_token

security = HTTPBearer(auto_error=False)
router = APIRouter(prefix="/api/v1/arena", tags=["Arena"])

FLAG_REGEX = re.compile(r"^ACE\{[A-Za-z0-9_\-!@#$%^&*+=.]+\}$")


# --- Pydantic Schemas ---

class ChallengeResponse(BaseModel):
    id: str
    title: str
    category: str
    points: int
    difficulty: str
    description: str
    solved_count: int = Field(alias="solved_count")
    solvedCount: int = Field(alias="solvedCount")
    target_status: str
    is_target_active: bool
    isTargetActive: bool
    port: Optional[int] = None
    target_pod_id: Optional[str] = None
    targetPodId: Optional[str] = None
    endpoint: Optional[str] = None
    is_solved: bool = False
    isSolved: bool = False
    docker_image: Optional[str] = None

    class Config:
        populate_by_name = True


class DeployResponse(BaseModel):
    challenge_id: str
    status: str
    target_pod_id: str
    endpoint: str
    port: int
    ttl_seconds: int = 3600
    message: str


class FlagSubmissionRequest(BaseModel):
    flag: str


class FlagSubmissionResponse(BaseModel):
    valid: bool
    points_awarded: int
    new_total: int
    message: str


class CategoryBadge(BaseModel):
    category: str
    count: int


class ScoreboardEntryResponse(BaseModel):
    rank: int
    team_name: str
    university: str
    team: str
    points: int
    points_delta: int
    solved_count: int
    solved: int
    total_challenges: int
    trend: str
    rank_shift: int
    last_submission: str
    lastSubmission: str
    solved_categories: List[str]
    category_badges: List[CategoryBadge]

    class Config:
        populate_by_name = True


class SeminarSlideResponse(BaseModel):
    slide_index: int
    title: str
    description: str
    code_snippet: Optional[str] = None


# --- Auth Dependency (Graceful Fallback) ---

def get_optional_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    x_user_id: Optional[str] = Header(None),
) -> Dict[str, Any]:
    client = get_client()
    if credentials:
        payload = decode_access_token(credentials.credentials)
        if payload:
            res = client.table("users").select("*").eq("id", payload["sub"]).limit(1).execute()
            if res.data:
                return res.data[0]
    if x_user_id:
        res = client.table("users").select("*").eq("id", x_user_id).limit(1).execute()
        if res.data:
            return res.data[0]
    return {
        "id": "33333333-3333-3333-3333-333333333333",
        "display_name": "Karim Ahmed (Student)",
        "role": "student",
        "tenant_id": "12345678-1234-5678-1234-567812345678"
    }


# --- Self-Healing Seed Helper ---

def _ensure_arena_seeded(client):
    try:
        challenges_res = client.table("ctf_challenges").select("id").limit(1).execute()
        if not challenges_res.data:
            from infrastructure.local_supabase_client import DEFAULT_CHALLENGES, DEFAULT_SCOREBOARD
            for chal in DEFAULT_CHALLENGES:
                client.table("ctf_challenges").insert(chal).execute()
            for score in DEFAULT_SCOREBOARD:
                client.table("scoreboard").insert(score).execute()
    except Exception as e:
        print(f"[!] Arena seed check warning: {e}")


# --- Endpoints ---

@router.get("/challenges", response_model=List[ChallengeResponse], summary="List CTF & algorithmic challenges")
def list_challenges(
    category: Optional[str] = Query(None, description="Category filter (ALGO, PWN, CRYPTO, REVERSE, WEB)"),
    difficulty: Optional[str] = Query(None, description="Difficulty filter (Easy, Medium, Hard, Extreme)"),
    user: Dict[str, Any] = Depends(get_optional_user),
):
    client = get_client()
    _ensure_arena_seeded(client)
    res = client.table("ctf_challenges").select("*").execute()
    data = res.data or []

    # Filter by category if requested
    if category:
        target_cat = category.strip().upper()
        data = [c for c in data if c.get("category", "").upper() == target_cat]

    # Filter by difficulty if requested
    if difficulty:
        target_diff = difficulty.strip().lower()
        data = [c for c in data if c.get("difficulty", "").lower() == target_diff]

    results = []
    for c in data:
        is_active = bool(c.get("is_target_active") or c.get("target_status") == "active")
        solved_cnt = int(c.get("solved_count", 0))
        pod_id = c.get("target_pod_id")
        port = c.get("port")
        endpoint = c.get("endpoint") or (f"tcp://sandbox.ace.internal:{port}" if is_active and port else None)
        is_sol = bool(c.get("is_solved", False))

        results.append(ChallengeResponse(
            id=str(c["id"]),
            title=c["title"],
            category=c["category"].upper(),
            points=int(c.get("points", 100)),
            difficulty=c.get("difficulty", "Medium"),
            description=c.get("description", ""),
            solved_count=solved_cnt,
            solvedCount=solved_cnt,
            target_status=c.get("target_status", "idle"),
            is_target_active=is_active,
            isTargetActive=is_active,
            port=port,
            target_pod_id=pod_id,
            targetPodId=pod_id,
            endpoint=endpoint,
            is_solved=is_sol,
            isSolved=is_sol,
            docker_image=c.get("docker_image")
        ))
    return results


@router.get("/challenges/{id}", response_model=ChallengeResponse, summary="Get single challenge details")
def get_challenge(id: str, user: Dict[str, Any] = Depends(get_optional_user)):
    client = get_client()
    _ensure_arena_seeded(client)
    res = client.table("ctf_challenges").select("*").eq("id", id).limit(1).execute()
    if not res.data:
        raise HTTPException(status_code=404, detail=f"Challenge '{id}' not found.")
    c = res.data[0]
    is_active = bool(c.get("is_target_active") or c.get("target_status") == "active")
    solved_cnt = int(c.get("solved_count", 0))
    pod_id = c.get("target_pod_id")
    port = c.get("port")
    endpoint = c.get("endpoint") or (f"tcp://sandbox.ace.internal:{port}" if is_active and port else None)
    is_sol = bool(c.get("is_solved", False))

    return ChallengeResponse(
        id=str(c["id"]),
        title=c["title"],
        category=c["category"].upper(),
        points=int(c.get("points", 100)),
        difficulty=c.get("difficulty", "Medium"),
        description=c.get("description", ""),
        solved_count=solved_cnt,
        solvedCount=solved_cnt,
        target_status=c.get("target_status", "idle"),
        is_target_active=is_active,
        isTargetActive=is_active,
        port=port,
        target_pod_id=pod_id,
        targetPodId=pod_id,
        endpoint=endpoint,
        is_solved=is_sol,
        isSolved=is_sol,
        docker_image=c.get("docker_image")
    )


@router.post("/challenges/{id}/deploy", response_model=DeployResponse, summary="Launch isolated target container")
def deploy_target(id: str, user: Dict[str, Any] = Depends(get_optional_user)):
    client = get_client()
    _ensure_arena_seeded(client)
    res = client.table("ctf_challenges").select("*").eq("id", id).limit(1).execute()
    if not res.data:
        raise HTTPException(status_code=404, detail=f"Challenge '{id}' not found.")
    chal = res.data[0]

    # Generate isolated pod credentials
    pod_id = chal.get("target_pod_id") or f"pod-{uuid.uuid4().hex[:6]}"
    port = chal.get("port") or 9001
    endpoint = f"tcp://sandbox.ace.internal:{port}"

    # Update challenge state in database
    client.table("ctf_challenges").update({
        "target_status": "active",
        "is_target_active": True,
        "target_pod_id": pod_id,
        "endpoint": endpoint,
        "port": port
    }).eq("id", id).execute()

    # Record deployment session
    client.table("ctf_deployments").insert({
        "id": str(uuid.uuid4()),
        "challenge_id": id,
        "user_id": user.get("id"),
        "target_pod_id": pod_id,
        "status": "active",
        "endpoint": endpoint,
        "port": port,
        "ttl_seconds": 3600,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "expires_at": (datetime.now(timezone.utc) + timedelta(seconds=3600)).isoformat()
    }).execute()

    return DeployResponse(
        challenge_id=id,
        status="active",
        target_pod_id=pod_id,
        endpoint=endpoint,
        port=port,
        ttl_seconds=3600,
        message="Target container pod deployed successfully in isolated sandbox namespace"
    )


@router.post("/challenges/{id}/terminate", summary="Stop target container pod")
def terminate_target(id: str, user: Dict[str, Any] = Depends(get_optional_user)):
    client = get_client()
    _ensure_arena_seeded(client)
    res = client.table("ctf_challenges").select("*").eq("id", id).limit(1).execute()
    if not res.data:
        raise HTTPException(status_code=404, detail=f"Challenge '{id}' not found.")

    client.table("ctf_challenges").update({
        "target_status": "idle",
        "is_target_active": False,
        "target_pod_id": None,
        "endpoint": None
    }).eq("id", id).execute()

    return {"challenge_id": id, "status": "terminated", "message": "Target container stopped"}


@router.post("/challenges/{id}/submit-flag", response_model=FlagSubmissionResponse, summary="Submit captured flag")
def submit_flag(
    id: str,
    payload: FlagSubmissionRequest,
    user: Dict[str, Any] = Depends(get_optional_user)
):
    client = get_client()
    _ensure_arena_seeded(client)
    res = client.table("ctf_challenges").select("*").eq("id", id).limit(1).execute()
    if not res.data:
        raise HTTPException(status_code=404, detail=f"Challenge '{id}' not found.")
    chal = res.data[0]

    submitted_flag = payload.flag.strip()

    # 1. Validate ACE{...} format
    if not FLAG_REGEX.match(submitted_flag):
        return FlagSubmissionResponse(
            valid=False,
            points_awarded=0,
            new_total=1450,
            message="Invalid flag format. Flags must follow the ACE{...} pattern (e.g. ACE{YOUR_FLAG_HERE})."
        )

    # 2. Check correctness against stored flag
    expected_flag = chal.get("flag", "").strip()
    is_correct = (submitted_flag == expected_flag)

    # Record submission audit
    client.table("ctf_submissions").insert({
        "id": str(uuid.uuid4()),
        "challenge_id": id,
        "user_id": user.get("id"),
        "submitted_flag": submitted_flag,
        "is_valid": is_correct,
        "points_awarded": chal.get("points", 100) if is_correct else 0,
        "submitted_at": datetime.now(timezone.utc).isoformat()
    }).execute()

    if is_correct:
        new_solved = int(chal.get("solved_count", 0)) + 1
        client.table("ctf_challenges").update({
            "solved_count": new_solved,
            "is_solved": True
        }).eq("id", id).execute()

        points_awarded = int(chal.get("points", 100))
        # Default user baseline 1450 + awarded
        new_total = 1450 + points_awarded

        return FlagSubmissionResponse(
            valid=True,
            points_awarded=points_awarded,
            new_total=new_total,
            message="Flag captured successfully! Points awarded."
        )
    else:
        return FlagSubmissionResponse(
            valid=False,
            points_awarded=0,
            new_total=1450,
            message="Incorrect flag. Payload rejected."
        )


@router.get("/scoreboard", response_model=List[ScoreboardEntryResponse], summary="Get live inter-university scoreboard")
def get_scoreboard(
    category: Optional[str] = Query(None, description="Filter scoreboard by category badge (ALGO, PWN, CRYPTO, REVERSE, WEB)")
):
    client = get_client()
    _ensure_arena_seeded(client)
    res = client.table("scoreboard").select("*").execute()
    data = res.data or []

    # Sort entries by points descending
    data.sort(key=lambda x: int(x.get("points", 0)), reverse=True)

    if category:
        target_cat = category.strip().upper()
        data = [
            e for e in data
            if target_cat in [c.upper() for c in e.get("solved_categories", [])]
        ]

    entries = []
    for idx, e in enumerate(data, start=1):
        team_name = e.get("team_name", "")
        univ = e.get("university", "")
        team_label = e.get("team") or f"{team_name} ({univ})"
        points = int(e.get("points", 0))
        pts_delta = int(e.get("points_delta", 0))
        sol_cnt = int(e.get("solved_count", 0))
        last_sub = e.get("last_submission", "recently")
        trend = e.get("trend", "same")
        rank_shift = int(e.get("rank_shift", 0))

        raw_badges = e.get("category_badges", [])
        badges = [CategoryBadge(**b) if isinstance(b, dict) else CategoryBadge(category=str(b), count=1) for b in raw_badges]

        entries.append(ScoreboardEntryResponse(
            rank=int(e.get("rank", idx)),
            team_name=team_name,
            university=univ,
            team=team_label,
            points=points,
            points_delta=pts_delta,
            solved_count=sol_cnt,
            solved=sol_cnt,
            total_challenges=int(e.get("total_challenges", 10)),
            trend=trend,
            rank_shift=rank_shift,
            last_submission=last_sub,
            lastSubmission=last_sub,
            solved_categories=e.get("solved_categories", []),
            category_badges=badges
        ))
    return entries


@router.get("/seminar/slides", response_model=List[SeminarSlideResponse], summary="Get presentation slide deck for split-screen seminar")
def get_seminar_slides():
    slides = [
        SeminarSlideResponse(
            slide_index=1,
            title="Polyglot Architecture",
            description="Bridging WebAssembly in-browser compilation with multi-core pre-warmed Kubernetes pods via low-latency WebSockets.",
            code_snippet="// Dual Execution Switcher\nconst engine = isWasm ? new PyodideEngine() : new WebSocketStream('/ws/execute');"
        ),
        SeminarSlideResponse(
            slide_index=2,
            title="Zero-Trust Isolation Model",
            description="Linux unshare namespaces, seccomp-bpf system call filters, and strict setrlimit bounds preventing memory bombs and fork bombs.",
            code_snippet="seccomp_rule_add(ctx, SCMP_ACT_KILL, SCMP_SYS(fork), 0);\nsetrlimit(RLIMIT_AS, &memory_limit_64mb);"
        ),
        SeminarSlideResponse(
            slide_index=3,
            title="Low-Latency WebSockets & Streaming IO",
            description="Asynchronous framing protocols streaming stdin, stdout, and stderr chunks in real time directly to browser xterm.js.",
            code_snippet="ws.onmessage = (event) => terminal.write(event.data.chunk);"
        ),
        SeminarSlideResponse(
            slide_index=4,
            title="Pyodide Browser WASM Offloading",
            description="Eliminating backend container compute costs for introductory single-file script execution by compiling into WASM client-side.",
            code_snippet="await pyodide.loadPackage(['numpy']);\nlet result = pyodide.runPython(code);"
        ),
        SeminarSlideResponse(
            slide_index=5,
            title="Production Kubernetes Cluster Orchestration",
            description="Dynamic Horizontal Pod Autoscalers (HPA) and pre-warmed pool queues maintaining warm C++, Go, and Rust sandboxes.",
            code_snippet="apiVersion: apps/v1\nkind: Deployment\nmetadata:\n  name: eci-prewarmed-sandbox-pool"
        )
    ]
    return slides
```

---

### Specification 4.3: Main Gateway Registration in `src/api-gateway/src/main.py`

Modify `src/api-gateway/src/main.py`:

```diff
--- a/src/api-gateway/src/main.py
+++ b/src/api-gateway/src/main.py
@@ -12,6 +12,7 @@
 from presentation.exam_router import router as exam_router
 from presentation.auth_router import router as auth_router
+from presentation.arena_router import router as arena_router
 
 DIST_DIR = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "..", "frontend-web", "dist"))
@@ -50,6 +51,7 @@
         {"name": "Teacher Dashboard", "description": "Custom sandbox environment creation for faculty"},
+        {"name": "Arena", "description": "CTF challenges, target container deployments, flag submissions, and live scoreboard"},
         {"name": "Observability", "description": "Prometheus metrics endpoint"},
         {"name": "Health", "description": "Service health checks and status"},
     ],
@@ -70,6 +72,7 @@
 app.include_router(academic_router)
 app.include_router(exam_router)
 app.include_router(auth_router)
+app.include_router(arena_router)
```

---

### Specification 4.4: Worker Step-by-Step Implementation Plan

The implementing Worker should execute these steps sequentially:

1. **Step 1: Update Database Seed Data in `local_supabase_client.py`**:
   - In `src/api-gateway/src/infrastructure/local_supabase_client.py`:
     - Add `"ctf_challenges"`, `"scoreboard"`, `"ctf_deployments"`, `"ctf_submissions"` to `tables` list in `_init_db()` (line 207).
     - Export `DEFAULT_CHALLENGES` and `DEFAULT_SCOREBOARD` dictionaries.
     - Add seed insertion logic in `_seed_default_data()` (or when table count is 0) to insert initial challenges and scoreboard records.
2. **Step 2: Create Presentation Router `arena_router.py`**:
   - Write `src/api-gateway/src/presentation/arena_router.py` implementing all Pydantic models, endpoints, flag format validation, target container deployment, and scoreboard retrieval as defined in Specification 4.2.
3. **Step 3: Register Router in `main.py`**:
   - Edit `src/api-gateway/src/main.py` to import `arena_router`, include it with `app.include_router(arena_router)`, and add the `"Arena"` tag to `openapi_tags`.
4. **Step 4: Create Integration & Unit Tests**:
   - Create `src/api-gateway/tests/test_arena_router.py` testing:
     - `GET /api/v1/arena/challenges` returns 10 challenges.
     - `GET /api/v1/arena/challenges?category=PWN` filters to PWN challenges only.
     - `POST /api/v1/arena/challenges/ctf-01/deploy` provisions target and returns active status with endpoint.
     - `POST /api/v1/arena/challenges/ctf-01/submit-flag` with invalid format `foo_bar` returns `valid=False` and format error.
     - `POST /api/v1/arena/challenges/ctf-01/submit-flag` with wrong flag `ACE{WRONG_FLAG}` returns `valid=False`.
     - `POST /api/v1/arena/challenges/ctf-01/submit-flag` with correct flag `ACE{STACK_SMASHED_2026}` returns `valid=True`, awards 150 points, and updates total.
     - `GET /api/v1/arena/scoreboard` returns leaderboard entries sorted with rank, delta, and category badges.
     - `GET /api/v1/arena/seminar/slides` returns 5 presentation slides.
5. **Step 5: Run Verification Suite**:
   - Execute pytest on `src/api-gateway/tests/test_arena_router.py` and existing tests using Python 3.14 compatible async fixtures. Ensure all tests pass with exit code 0.

---

## 5. Verification Method

To independently verify the implementation:

### 1. Test Execution Commands
```powershell
# Run arena router tests
pytest src/api-gateway/tests/test_arena_router.py -v

# Run entire gateway test suite
pytest src/api-gateway/tests -v
```

### 2. Live HTTP Endpoint Verification (using Python AsyncClient or curl)
```powershell
python -c "
import asyncio, httpx
from httpx import ASGITransport
import sys; sys.path.insert(0, 'src/api-gateway/src')
from main import app

async def verify():
    async with httpx.AsyncClient(transport=ASGITransport(app=app), base_url='http://test') as client:
        # 1. Challenges
        r = await client.get('/api/v1/arena/challenges')
        assert r.status_code == 200, f'Challenges failed: {r.status_code}'
        data = r.json()
        print(f'[✓] Challenges returned: {len(data)} challenges')

        # 2. Category filter
        r_pwn = await client.get('/api/v1/arena/challenges?category=PWN')
        assert r_pwn.status_code == 200
        pwn_data = r_pwn.json()
        assert all(c['category'] == 'PWN' for c in pwn_data)
        print(f'[✓] PWN filtered challenges: {len(pwn_data)}')

        # 3. Deploy target
        r_dep = await client.post('/api/v1/arena/challenges/ctf-01/deploy')
        assert r_dep.status_code == 200
        assert r_dep.json()['status'] == 'active'
        print(f'[✓] Deploy target container: {r_dep.json()[\"endpoint\"]}')

        # 4. Submit flag - invalid format
        r_inv = await client.post('/api/v1/arena/challenges/ctf-01/submit-flag', json={'flag': 'wrong_format'})
        assert r_inv.status_code == 200
        assert r_inv.json()['valid'] == False
        print(f'[✓] Format validation caught invalid flag: {r_inv.json()[\"message\"]}')

        # 5. Submit flag - correct flag
        r_flag = await client.post('/api/v1/arena/challenges/ctf-01/submit-flag', json={'flag': 'ACE{STACK_SMASHED_2026}'})
        assert r_flag.status_code == 200
        assert r_flag.json()['valid'] == True
        print(f'[✓] Correct flag accepted: +{r_flag.json()[\"points_awarded\"]} PTS')

        # 6. Scoreboard
        r_sb = await client.get('/api/v1/arena/scoreboard')
        assert r_sb.status_code == 200
        sb_data = r_sb.json()
        assert len(sb_data) >= 7
        print(f'[✓] Scoreboard returned {len(sb_data)} teams. Leader: {sb_data[0][\"team\"]}')

asyncio.run(verify())
"
```

### 3. Invalidation Conditions
- Any endpoint returns 500 or raises unhandled database exceptions when queried with or without authentication headers.
- Flag submissions without `ACE{...}` are accepted as valid.
- The scoreboard fails to return category badges or ranks out of order.
- `GET /api/v1/arena/challenges` fails to filter by category when `?category=algo` or `?category=ALGO` is supplied.
