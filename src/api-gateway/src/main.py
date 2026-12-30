from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, RedirectResponse
from fastapi.middleware.cors import CORSMiddleware
import os
from presentation.execution_ws import router as execution_router
from presentation.routers import router as enroll_router
from presentation.teacher_router import router as teacher_router
from presentation.metrics_router import router as metrics_router
from presentation.academic_router import router as academic_router
from presentation.exam_router import router as exam_router
from presentation.auth_router import router as auth_router
from presentation.arena_router import router as arena_router
from presentation.audit_router import router as audit_router

DIST_DIR = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "..", "frontend-web", "dist"))

app = FastAPI(
    title="ECI API Gateway",
    description="""
**Polyglot Microservices Platform** -- Curriculum-Aware Academic Cloud Infrastructure.

Provides secure, zero-trust, high-performance backend for executing untrusted student code natively.
Multi-tenant SaaS platform with JWT authentication, role-based access control, and real-time interactive & batch code execution via WebSockets.

## Authentication
- **Bearer JWT** via `Authorization` header (primary)
- **X-User-ID / X-User-Role** headers (legacy fallback)

## Execution Modes
- **Batch**: Submit code -> backend executes -> returns result (one-way)
- **Interactive**: Real-time bidirectional stdin/stdout streaming via WebSocket relay

## Key Features
- Auto-grading with hidden test cases
- Prometheus metrics
- Compute credit billing system
- Custom pod environments for faculty
- WebAssembly (WASM) lightweight payload offloading
    """,
    version="1.0.0",
    contact={
        "name": "Polyglot Team",
        "url": "https://github.com/sh4dhub4b4/polyglot-microservices-platform",
    },
    openapi_tags=[
        {"name": "Auth", "description": "User registration, login, and JWT token management"},
        {"name": "Academic", "description": "Teacher & student endpoints: courses, assignments, submissions, grading, billing"},
        {"name": "Enrollments", "description": "Student course enrollment management"},
        {"name": "Teacher Dashboard", "description": "Custom sandbox environment creation for faculty"},
        {"name": "Arena", "description": "CTF challenges, target container deployments, flag submissions, and live scoreboard"},
        {"name": "Observability", "description": "Prometheus metrics endpoint"},
        {"name": "Health", "description": "Service health checks and status"},
    ],
)

cors_origins = os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- API routes (matched first) ---
app.include_router(execution_router)
app.include_router(enroll_router)
app.include_router(teacher_router)
app.include_router(metrics_router)
app.include_router(academic_router)
app.include_router(exam_router)
app.include_router(auth_router)
app.include_router(arena_router)
app.include_router(audit_router)

@app.get("/api/health", summary="Health check", tags=["Health"])
def api_health():
    return {"status": "Gateway is alive"}

# --- Serve frontend dist/ ---
if os.path.isdir(DIST_DIR):
    app.mount("/assets", StaticFiles(directory=os.path.join(DIST_DIR, "assets")), name="assets")

    @app.get("/{full_path:path}", include_in_schema=False)
    async def serve_spa(full_path: str):
        file_path = os.path.join(DIST_DIR, full_path)
        if os.path.isfile(file_path):
            return FileResponse(file_path)
        return FileResponse(os.path.join(DIST_DIR, "index.html"))