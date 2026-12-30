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
    solved_count: int = Field(default=0, alias="solved_count")
    solvedCount: int = Field(default=0, alias="solvedCount")
    target_status: str = "idle"
    is_target_active: bool = False
    isTargetActive: bool = False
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

    user_id = user.get("id") if user else None

    if not is_correct:
        # Record submission audit for failed attempt
        client.table("ctf_submissions").insert({
            "id": str(uuid.uuid4()),
            "challenge_id": id,
            "user_id": user_id,
            "submitted_flag": submitted_flag,
            "is_valid": False,
            "points_awarded": 0,
            "submitted_at": datetime.now(timezone.utc).isoformat()
        }).execute()

        return FlagSubmissionResponse(
            valid=False,
            points_awarded=0,
            new_total=1450,
            message="Incorrect flag. Payload rejected."
        )

    # 3. Check for duplicate solve (idempotency)
    # If already solved by the user/challenge (is_solved is True or submission exists)
    has_user_prior_solve = False
    if user_id:
        prior_res = client.table("ctf_submissions").select("id").eq("challenge_id", id).eq("user_id", user_id).eq("is_valid", True).execute()
        if prior_res.data:
            has_user_prior_solve = True

    is_already_solved = bool(chal.get("is_solved") or chal.get("isSolved") or has_user_prior_solve)
    chal_points = int(chal.get("points", 100))

    if is_already_solved:
        # Record duplicate submission audit with 0 points awarded
        client.table("ctf_submissions").insert({
            "id": str(uuid.uuid4()),
            "challenge_id": id,
            "user_id": user_id,
            "submitted_flag": submitted_flag,
            "is_valid": True,
            "points_awarded": 0,
            "submitted_at": datetime.now(timezone.utc).isoformat()
        }).execute()

        return FlagSubmissionResponse(
            valid=True,
            points_awarded=0,
            new_total=1450 + chal_points,
            message="Flag already submitted and verified for this challenge."
        )

    # 4. First-time solve: record audit, increment solved_count, mark solved, and award points
    client.table("ctf_submissions").insert({
        "id": str(uuid.uuid4()),
        "challenge_id": id,
        "user_id": user_id,
        "submitted_flag": submitted_flag,
        "is_valid": True,
        "points_awarded": chal_points,
        "submitted_at": datetime.now(timezone.utc).isoformat()
    }).execute()

    new_solved = int(chal.get("solved_count", 0)) + 1
    client.table("ctf_challenges").update({
        "solved_count": new_solved,
        "solvedCount": new_solved,
        "is_solved": True,
        "isSolved": True
    }).eq("id", id).execute()

    new_total = 1450 + chal_points
    return FlagSubmissionResponse(
        valid=True,
        points_awarded=chal_points,
        new_total=new_total,
        message="Flag captured successfully! Points awarded."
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
        pts_delta_raw = e.get("points_delta", 0)
        try:
            pts_delta = int(str(pts_delta_raw).replace("+", ""))
        except (ValueError, TypeError):
            pts_delta = 0
        sol_cnt = int(e.get("solved_count", e.get("solved", 0)))
        last_sub = e.get("last_submission", e.get("lastSubmission", "recently"))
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
