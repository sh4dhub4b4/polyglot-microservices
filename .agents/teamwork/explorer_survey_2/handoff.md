# Backend Microservices, API Gateway, Data Models & Local Emulation Investigation Report

**Author**: Survey Explorer 2 (Backend Microservices & Gateway Specialist)  
**Date**: 2026-10-11  
**Scope**: Backend microservices, API Gateway routes, database architecture, local SQLite emulation, seed data, and acceptance criteria gap analysis across R1–R4.

---

## 1. Observation

### 1.1 Microservices Architecture & Layout
From inspection of the workspace root and `src/` directory:
- **`src/api-gateway/`**:
  - **Language & Runtime**: Python 3.11+ / FastAPI (`fastapi==0.110.0`, `uvicorn[standard]==0.27.1`).
  - **Entrypoint**: `src/api-gateway/src/main.py:16` running `uvicorn main:app --app-dir src --host 0.0.0.0 --port 8080`.
  - **Responsibilities**: HTTP/REST routing, JWT token auth, WebSocket execution relay (`/ws/execute`), Prometheus metrics (`/metrics`), SPA static dist serving (`/{full_path:path}`).
- **`src/environment-orchestrator/`**:
  - **Language & Runtime**: Python 3.11+ (Clean Architecture).
  - **Entrypoint**: `src/environment-orchestrator/src/worker.py` (and `src/environment-orchestrator/src/main.py:1`).
  - **Responsibilities**: Consumes jobs from Redis `execution_queue`, provisions sandbox environments via `K8sProvisionerAdapter` (in K8s mode) or `LocalProvisionerAdapter` (in `dev_local` mode), POSTs code to execution engine over HTTP, and publishes status back to Redis Pub/Sub (`task_status_{task_id}`).
- **`src/cpp-processing-engine/`**:
  - **Language & Runtime**: C++17 (`CMakeLists.txt:1`, compiled with GCC/Clang).
  - **Entrypoint**: `src/cpp-processing-engine/src/main.cpp:1`.
  - **Responsibilities**: Sandboxed low-latency code execution engine listening on HTTP port `8080` (or `8081` in local mode). Implements Strategy pattern (`IExecutionStrategy.hpp`, `CppStrategy.hpp`, `PythonStrategy.hpp`, `JavaStrategy.hpp`, `GoStrategy.hpp`, `RustStrategy.hpp`, `NodeStrategy.hpp`, `CSharpStrategy.hpp`, `WasmStrategy.hpp`, etc.). Uses Linux `unshare(CLONE_NEWNS)`, `tmpfs` RAM disk, and `seccomp-bpf` syscall filters (`SecurityContainer.hpp`).
- **`src/gui-processing-engine/`**:
  - **Language & Runtime**: C++17, X11, OpenGL, Xvfb (`Dockerfile.gui:1`).
  - **Entrypoint**: `src/gui-processing-engine/src/main.cpp`.
  - **Responsibilities**: Interactive graphical rendering engine for OpenGL and Java Swing with VNC/WebSocket streaming.
- **`src/ai-worker/`**:
  - **Language & Runtime**: Python / FastAPI (`main.py:1`).
  - **Entrypoint**: `src/ai-worker/main.py`.
  - **Responsibilities**: Health check stub returning `{"status": "healthy", "message": "Infrastructure is operational!"}`.
- **`worker/`**:
  - **Language & Runtime**: TypeScript / Wrangler (`package.json`, `wrangler.toml`).
  - **Responsibilities**: Cloudflare Edge Worker stub.

### 1.2 Inter-Service Communication Protocols
- **HTTP / REST**:
  - API Gateway listens on port `8080` for client requests (`/api/v1/*`, `/api/health`).
  - Orchestrator sends code payloads to Processing Engine via HTTP POST at `http://<engine_ip>:8080/execute` (`HttpExecutorAdapter.hpp`).
- **WebSockets**:
  - Client connects to Gateway at `ws://<host>/ws/execute` (`execution_ws.py:17`).
  - Bidirectional streaming for execution status and interactive stdin/stdout relay.
- **Redis Queue & Pub/Sub**:
  - Queue `execution_queue`: Gateway pushes task payloads (`execution_ws.py:107`), Orchestrator worker pops (`worker.py:100`).
  - Pub/Sub `task_status_{task_id}`: Orchestrator publishes real-time status updates (`worker.py:48`), Gateway subscribes and forwards to client WebSocket (`execution_ws.py:114`, `execution_ws.py:157`).
  - Pub/Sub `task_stdin_{task_id}`: Gateway publishes live stdin inputs (`execution_ws.py:134`), Orchestrator relays to engine process pipe (`ws_relay_adapter.py`).
- **gRPC**:
  - No active gRPC wire protocols exist in the codebase. Mentioned only in academic curriculum syllabus (`CSE 4101` description and quiz).

### 1.3 Database Architecture & `USE_LOCAL_DB=true` Support
- **Dual-Mode Client**:
  - `src/api-gateway/src/infrastructure/supabase_client.py:6`:
    ```python
    _use_local = os.getenv("USE_LOCAL_DB", "").lower() in ("true", "1", "yes") or _url in ("", "local")
    ```
  - When `USE_LOCAL_DB=true` or when remote Supabase connection fails (`supabase_client.py:28`), it instantiates `LocalSupabaseClient()` from `src/api-gateway/src/infrastructure/local_supabase_client.py`.
- **Local SQLite Implementation**:
  - File path: `src/api-gateway/platform_local.db` (`local_supabase_client.py:17`).
  - Storage format: Every table is created as `CREATE TABLE IF NOT EXISTS {table_name} (id TEXT PRIMARY KEY, data TEXT)` (`local_supabase_client.py:87`, `215`). Rows store serialized JSON blobs.
  - Fluent Query Interface: Drop-in PostgREST emulation supporting `.table()`, `.select()`, `.eq()`, `.neq()`, `.in_()`, `.order()`, `.limit()`, `.insert()`, `.update()`, `.delete()`, `.execute()`. Also emulates inner join on `course_offerings` (`local_supabase_client.py:110-118`).
- **Existing Table Definitions in SQLite**:
  Inspected via direct python sqlite3 query on `platform_local.db`:
  `['pod_catalog', 'tenants', 'users', 'course_catalog', 'semesters', 'course_offerings', 'enrollments', 'assignments', 'announcements', 'submissions', 'billing_transactions', 'exams', 'exam_questions', 'exam_sessions', 'exam_submissions', 'course_modules', 'course_resources', 'tenant_enabled_pods']`
- **Current Row Counts in `platform_local.db`**:
  ```json
  {
    "pod_catalog": 8,
    "tenants": 2,
    "users": 4,
    "course_catalog": 3,
    "semesters": 2,
    "course_offerings": 2,
    "enrollments": 2,
    "assignments": 2,
    "announcements": 1,
    "submissions": 0,
    "billing_transactions": 0,
    "exams": 0,
    "exam_questions": 0,
    "exam_sessions": 0,
    "exam_submissions": 0,
    "course_modules": 0,
    "course_resources": 0,
    "tenant_enabled_pods": 8
  }
  ```

### 1.4 Mock Seed Data Status
- **Classroom Hub (R1)**:
  - Seeded in `local_supabase_client.py:223-412`:
    - 1 default tenant: `Polyglot University` (`12345678-1234-5678-1234-567812345678`).
    - 3 demo users with bcrypt passwords:
      - Admin: `admin@polyglot.edu` / `Admin123!` (role: `admin`)
      - Faculty: `faculty@polyglot.edu` / `Faculty123!` (role: `faculty`)
      - Student: `student@polyglot.edu` / `Student123!` (role: `student`)
    - 2 Semesters: `Fall 2026`, `Spring 2026`.
    - 3 Courses: `CSE 4101` (Distributed Systems), `CSE 3205` (Operating Systems), `SEC 5302` (CTF Arena).
    - 2 Offerings: `CSE 4101 Sec 01`, `CSE 3205 Sec 02` (taught by Prof. Dr. Rahman).
    - 2 Enrollments: student enrolled in both offerings.
    - 2 Assignments: `Lab 04: Raft Consensus in C++`, `Quiz 02: gRPC Serialization`.
    - 1 Announcement: Welcome announcement for `CSE 4101`.
  - **UNSEEDED in SQLite**:
    - `course_modules`: **0 rows** (Units -> Modules -> Topics hierarchy is completely empty).
    - `course_resources`: **0 rows** (Resource uploads & external links drawer is empty).
    - `exams` & `exam_questions`: **0 rows** (Secure Exam Center is empty).
    - `submissions`: **0 rows** (Gradebook has no historical student submissions).
    - `billing_transactions`: **0 rows**.
- **Dev Code-Workspace (R2)**:
  - 8 pods seeded in `pod_catalog` (`cpp-basic`, `python-ds`, `go-sys`, `rust-sys`, `java-basic`, `csharp-dotnet`, `node-js`, `wasm-cpp`).
  - In `local_executor.py:76-85`, only `cpp-basic`/`c-basic` (via local `g++`) and `python`/`python-ds` (via local `python`) are supported for direct subprocess execution. Other runtimes return error unless routed to containerized pod.
  - Hybrid execution toggle: `Workspace.tsx:135` has dropdown with `python-wasm` vs server pods. `executionService.ts:106` calls Pyodide CDN in browser.
- **Arena, Seminars & Competitions (R3)**:
  - **0 database tables exist in SQLite** for CTF targets, challenges, live scoreboards, or seminars.
  - Implemented entirely as hardcoded in-memory React state in `src/frontend-web/src/pages/ArenaPage.tsx:28-79`:
    - `INITIAL_CHALLENGES`: 4 challenges (Buffer Overflow 101, Zero-Knowledge Math Leak, K8s NetworkPolicy Pivot, High-Concurrency Polyglot Sieve).
    - `INITIAL_SCOREBOARD`: 5 university teams (ByteKnights, NullPointers, ZeroTrust Warriors, CodeCrushers, CyberHuskies).
    - `handleDeployTarget`: Uses `setTimeout` to simulate pod spinup (`ArenaPage.tsx:109-117`).
    - `handleFlagSubmit`: Evaluates `flagInput.includes('ACE{')` client-side (`ArenaPage.tsx:124-133`).
    - Seminar mode: Renders 5 slide decks with client-side interactive scratchpad (`ArenaPage.tsx:422-516`).

### 1.5 API Gateway Routes vs Acceptance Criteria
Mapped routes in `src/api-gateway/src/presentation/`:
- **Academic Router (`academic_router.py`)**:
  - `/api/v1/academic/catalog` (GET, POST, GET/{id}, PATCH/{id}, DELETE/{id})
  - `/api/v1/academic/semesters` (GET, POST)
  - `/api/v1/academic/teacher/courses` (GET, POST)
  - `/api/v1/academic/student/courses` (GET)
  - `/api/v1/academic/student/enroll` (POST, DELETE/{id})
  - `/api/v1/academic/teacher/assignments` (GET, POST, PATCH/{id}, DELETE/{id})
  - `/api/v1/academic/teacher/assignments/{id}/submissions` (GET)
  - `/api/v1/academic/student/assignments/{id}/submit` (POST — triggers `run_grader`)
  - `/api/v1/academic/student/my-submissions` (GET)
  - `/api/v1/academic/student/grades` (GET)
  - `/api/v1/academic/teacher/submissions/{id}/grade` (PATCH — manual override)
  - `/api/v1/academic/teacher/courses/{id}/gradebook` (GET)
  - `/api/v1/academic/teacher/courses/{id}/modules` (GET, POST, PATCH/{id}, DELETE/{id})
  - `/api/v1/academic/student/courses/{id}/modules` (GET)
  - `/api/v1/academic/teacher/courses/{id}/resources` (GET, POST, DELETE/{id})
  - `/api/v1/academic/student/courses/{id}/resources` (GET)
  - `/api/v1/academic/teacher/courses/{id}/announcements` (GET, POST, DELETE)
  - `/api/v1/academic/student/courses/{id}/announcements` (GET)
  - `/api/v1/academic/teacher/courses/{id}/roster` (GET, POST /enroll)
  - `/api/v1/academic/billing/credits` (GET)
  - `/api/v1/academic/admin/tenant/*` (PATCH credits, GET burn-rate, POST force-wasm)
- **Exam Router (`exam_router.py`)**:
  - `/api/v1/academic/teacher/exams` (GET, POST, GET/{id}, PATCH/{id}, DELETE/{id})
  - `/api/v1/academic/teacher/exams/{id}/questions` (GET, POST, PATCH/{id}, DELETE/{id})
  - `/api/v1/academic/teacher/exams/{id}/sessions` (GET, GET/{id})
  - `/api/v1/academic/student/exams` (GET)
  - `/api/v1/academic/student/exams/{id}/start` (POST)
  - `/api/v1/academic/student/exams/{id}/session` (GET)
  - `/api/v1/academic/student/exams/{id}/submit` (POST)
  - `/api/v1/academic/student/exams/{id}/finish` (POST)
  - `/api/v1/academic/student/exams/{id}/results` (GET)
- **Auth Router (`auth_router.py`)**:
  - `/api/v1/auth/login` (POST)
  - `/api/v1/auth/register` (POST)
- **Execution WebSocket (`execution_ws.py`)**:
  - `/ws/execute` (WS)
- **Metrics Router (`metrics_router.py`)**:
  - `/metrics` (GET — Prometheus)
- **Teacher Pod Customizer (`teacher_router.py`)**:
  - `/api/v1/teacher/env/customize` (POST)

### 1.6 Execution Metrics & Auto-Grader Observation
- In `src/api-gateway/src/use_cases/grader_service.py:198-210`:
  - `execution_time_ms = round((time.time() - start_time) * 1000, 2)` (measured via Python wall-clock elapsed time).
  - `memory_usage_kb = 0.0` (line 209: hardcoded to `0.0`).
  - `exit_code = exit_code` (captured from child process).
- In `src/api-gateway/src/presentation/academic_router.py:513-520` (`teacher_gradebook`):
  - When returning student submissions in the gradebook response, `execution_time_ms`, `memory_usage_kb`, and `exit_code` are omitted from the serialized dictionary.
  - In `GradebookPage.tsx:179-184`:
    ```typescript
    {sub.execution_time_ms != null && <span>{sub.execution_time_ms}ms</span>}
    {sub.memory_usage_kb != null && sub.memory_usage_kb > 0 && <span>{sub.memory_usage_kb}KB</span>}
    ```
    Metrics cannot be displayed in Gradebook due to omission in the backend endpoint.

### 1.7 Verification Commands and Results
- **Frontend Build**:
  - Command: `npm run build` in `src/frontend-web`.
  - Result: Exit code 0, 70 modules transformed in 707ms, 0 TypeScript errors.
- **Platform Verification**:
  - Command: `python verify_platform.py`.
  - Result: Exit code 0, Auth & RBAC OK, Python & C++17 execution OK, Academic Auto-Grader OK, Frontend bundle OK (runtime: 8.38s).
- **Backend Unit Tests**:
  - Command: `pytest src/api-gateway/tests`.
  - Result: 19 passed, 5 skipped (integration tests requiring live daemon), 0 failures.
- **Grader Local Test**:
  - Command: `python scripts/test_grader_local.py`.
  - Result: C++ passed 2/2 in 4464.3ms, Python passed 1/1.

---

## 2. Logic Chain

1. **Classroom Hub Module & Exam Readiness**:
   - `ORIGINAL_REQUEST.md:16` requires "Course offerings, semester picker, syllabus & hierarchical module breakdown (Units -> Modules -> Topics)."
   - `ORIGINAL_REQUEST.md:18` requires "Secure Exam Center: fullscreen proctored test-taking flow, live countdown timer, question switcher, real-time submission status."
   - `local_supabase_client.py:207-213` declares `course_modules`, `exams`, `exam_questions`, and `course_resources` tables.
   - However, `_seed_default_data()` (lines 223-412) inserts zero records into `course_modules`, `course_resources`, `exams`, and `exam_questions`.
   - Inspection of `platform_local.db` confirms row count for these 4 tables is exactly 0.
   - Therefore, out-of-the-box local emulation cannot render module hierarchies, exam questions, or course resources without seeding data into these tables.

2. **Auto-Grader Execution Metrics (RAM KB & ms)**:
   - `ORIGINAL_REQUEST.md:40` acceptance criteria states: "Auto-grader displays runtime in ms and memory in KB."
   - `grader_service.py:209` sets `memory_usage_kb=0.0`.
   - `academic_router.py:513-520` excludes `execution_time_ms` and `memory_usage_kb` from the `/teacher/courses/{id}/gradebook` JSON response.
   - `GradebookPage.tsx:182` checks `sub.memory_usage_kb > 0`.
   - Therefore, memory in KB will always evaluate to falsy/hidden, and runtime ms will not appear in the Gradebook view until the endpoint serializes these fields and `grader_service.py` supplies non-zero RAM metrics (or deterministic simulated metrics for local mode).

3. **Arena, Seminars & Competitions (Pillar 3) Architecture**:
   - `ORIGINAL_REQUEST.md:27-35` defines R3 & R4: "Real-time live scoreboard with animated rank shifts... Dynamic CTF challenge portal: target container launch status, flag submission... Seminar / Presentation split screen... Pre-populate rich mock seed data across all 3 pillars in the local environment and SQLite database (USE_LOCAL_DB=true)."
   - Acceptance criteria line 38 states: "Local SQLite database and API Gateway endpoints return rich mock data for courses, modules, assignments, problems, and CTF targets."
   - Searching `src/api-gateway` reveals zero routes matching `/arena`, `/ctf`, `/scoreboard`, or `/seminar`.
   - Searching `platform_local.db` reveals zero tables matching CTF targets or scoreboard entries.
   - Instead, `ArenaPage.tsx` implements Pillar 3 entirely in React state with hardcoded arrays (`INITIAL_CHALLENGES`, `INITIAL_SCOREBOARD`) and mock timer intervals.
   - Therefore, while Pillar 3 is interactive in the browser UI, it does not currently satisfy the backend requirement for "API Gateway endpoints return rich mock data for... CTF targets and problems" and SQLite persistence.

4. **Dev Code-Workspace (R2) Hybrid Switcher**:
   - `ORIGINAL_REQUEST.md:23` requires: `Hybrid Execution switcher toggle: "Browser WASM (Instant/Free)" vs "Isolated K8s Sandbox (C++, Python, Rust, Go, JVM, .NET)"`.
   - In `Workspace.tsx:135-145`, the execution environment is selected from a generic language select dropdown (`LANGUAGES`), containing both server environments and `python-wasm`.
   - While the execution plumbing exists (`runWasm` via Pyodide and `runCode` via WebSocket), there is no dedicated visual toggle switch between "Browser WASM" and "Isolated Sandbox Pod".

---

## 3. Caveats

1. **Containerized Pod Engines in Local Windows**: The pre-warmed Kubernetes pod pool and Linux `unshare`/`seccomp` sandboxes (`k8s/08-prewarmed-engines.yaml`, `src/cpp-processing-engine`) require a Linux kernel or Docker Desktop with Kubernetes enabled. Under Windows native PowerShell execution without K8s running, the platform operates in local mode (`LocalProvisionerAdapter` or `execute_local`), which relies on host compilers (`g++`, `python`).
2. **Pyodide WASM Network Dependency**: `executionService.ts:118` loads Pyodide from `https://cdn.jsdelivr.net/pyodide/v0.24.1/full/`. If the machine is completely air-gapped without internet access, WASM execution will fail unless cached locally.
3. **Database Reset Behavior**: `LocalSupabaseClient._seed_default_data()` only triggers when `SELECT COUNT(*) FROM tenants == 0`. If `platform_local.db` already exists on disk, updating `_seed_default_data()` in code will not re-seed existing databases unless the database file is regenerated or an explicit seed script is run.

---

## 4. Conclusion

The Polyglot Microservices Platform has a robust and modular foundation:
- The FastAPI Gateway, Clean Architecture Orchestrator, C++17 processing engine, and React 19 / Vite frontend are well-structured and functional.
- The frontend builds with 0 errors (`npm run build` passes in 707ms).
- Authentication, role-based access control (Admin, Faculty, Student), and basic course management function cleanly.
- Local SQLite database emulation (`USE_LOCAL_DB=true`) is fully operational for core academic entities.

However, to achieve 100% compliance with the R1–R4 acceptance criteria, the following specific gaps must be addressed by implementers:
1. **Seed Data Gaps (R1 & R4)**:
   - Seed `course_modules` with a multi-level hierarchy (`Units -> Modules -> Topics`) for `CSE 4101` and `CSE 3205`.
   - Seed `course_resources` with lecture PDFs and external repository links.
   - Seed `exams` and `exam_questions` so students can immediately test the Secure Exam Center out of the box.
   - Seed `submissions` with execution metrics (ms, KB, exit code) so the Gradebook and Analytics dashboards display populated data immediately.
2. **Auto-Grader Metrics Gap (R1)**:
   - Update `grader_service.py` to capture or estimate memory usage in KB (e.g., using Windows process memory counters or deterministic process sizing instead of `0.0`).
   - Update `academic_router.py:teacher_gradebook` to serialize `execution_time_ms`, `memory_usage_kb`, and `exit_code` inside the `submissions` list.
3. **Pillar 3 Backend & Gateway Gap (R3 & R4)**:
   - Add SQLite tables and API Gateway endpoints for CTF challenges (`/api/v1/arena/challenges`), target deployment status (`/api/v1/arena/challenges/{id}/deploy`), flag verification (`/api/v1/arena/challenges/{id}/submit-flag`), and live scoreboard entries (`/api/v1/arena/scoreboard`).
   - Wire `ArenaPage.tsx` to fetch from these endpoints with fallback to local mock data.
4. **Dev Workspace UI Polish (R2)**:
   - Provide an explicit "Browser WASM (Instant/Free)" vs "Isolated K8s Sandbox" toggle switcher button in the Activity Bar / Workspace header.

---

## 5. Verification Method

To independently verify all findings in this report, execute the following commands in the workspace root:

1. **Verify Frontend Build**:
   ```powershell
   cd "e:\Cores of ACE\polyglot-microservices-platform\src\frontend-web"
   npm run build
   ```
   *Expected*: Zero TypeScript errors, exit code 0.

2. **Verify SQLite Database Schema & Row Counts**:
   ```powershell
   cd "e:\Cores of ACE\polyglot-microservices-platform"
   python -c "import sqlite3; conn = sqlite3.connect('src/api-gateway/platform_local.db'); cur = conn.cursor(); cur.execute('SELECT name FROM sqlite_master WHERE type=\'table\''); tables = [t[0] for t in cur.fetchall()]; print({t: cur.execute('SELECT count(id) FROM ' + t).fetchone()[0] for t in tables})"
   ```
   *Expected*: Confirms `course_modules: 0`, `course_resources: 0`, `exams: 0`, `submissions: 0`, and no CTF/scoreboard tables.

3. **Verify Local Grader Execution & Memory Hardcoding**:
   ```powershell
   python scripts/test_grader_local.py
   ```
   *Inspect file*: `src/api-gateway/src/use_cases/grader_service.py:209` confirming `memory_usage_kb=0.0`.

4. **Verify Backend Unit Tests**:
   ```powershell
   pytest src/api-gateway/tests
   ```
   *Expected*: 19 passed, 5 skipped.

5. **Verify End-to-End Capabilities**:
   ```powershell
   python verify_platform.py
   ```
   *Expected*: All 4 low-level verification checks pass with exit code 0.
