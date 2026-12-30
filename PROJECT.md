# Project: Polyglot Microservices Platform (Ace 2.0 / Academic Cloud)

## Architecture
The platform is a multi-tier, polyglot cloud platform providing an Academic Classroom Hub, a Dev Code-Workspace, and a Competitive Arena/CTF/Seminar ecosystem. It operates in dual mode: Production (Kubernetes clusters, distributed engines, Redis Pub/Sub, PostgreSQL/Supabase) and Local Emulation (`USE_LOCAL_DB=true` SQLite, subprocess/in-memory compilers, browser WASM via Pyodide).

### Architecture Components & Data Flow
1. **Frontend Web (`src/frontend-web`)**:
   - Modern React 19.2 + TypeScript 6.0 + Vite 8 + TailwindCSS 4 SPA.
   - Monaco Editor (`@monaco-editor/react`), xterm.js (`@xterm/xterm`), Zustand state stores.
   - Dual execution engine: In-Browser WASM (Pyodide) for zero-latency, and WebSocket (`/ws/execute`) to backend runner.
   - Dual data sourcing: Real-time REST API consumption with graceful local seed data fallback for offline resilience.
2. **API Gateway (`src/api-gateway`)**:
   - FastAPI asynchronous gateway listening on port 8080.
   - Routing: Academic (`/api/v1/academic/*`), Exams (`/api/v1/academic/teacher/exams/*`, `/api/v1/academic/student/exams/*`), Arena/CTF (`/api/v1/arena/*`), Auth (`/api/v1/auth/*`), WebSocket (`/ws/execute`).
   - SQLite Local Client (`src/api-gateway/src/infrastructure/local_supabase_client.py`): Drop-in PostgREST-compatible data engine with persistent tables in `platform_local.db`.
3. **Execution & Grading Engine (`src/environment-orchestrator`, `src/cpp-processing-engine`, `grader_service.py`)**:
   - Local and containerized code execution with process resource monitoring (runtime ms, RAM KB, exit code, stdout/stderr streaming).
4. **Arena & Live Competition Services**:
   - CTF challenge management, sandboxed target container state, flag verification (`ACE{...}`), real-time scoreboard with animated rank deltas, and split-screen seminar presentation streaming.

---

## Feature Inventory
| # | Feature | Description | Milestone | Source |
|---|---------|-------------|-----------|--------|
| 1 | R1.1 Role-Based Views | Dedicated views and actions for Admin, Faculty, and Student with demo switcher | M2 | ORIGINAL_REQUEST §R1 |
| 2 | R1.2 Course Offerings & Semesters | Semester picker dropdown, course offerings filtering, and semester management | M2 | ORIGINAL_REQUEST §R1 |
| 3 | R1.3 Syllabus & Module Hierarchy | Units -> Modules -> Topics hierarchical breakdown with badges & syllabus drawer | M2 | ORIGINAL_REQUEST §R1 |
| 4 | R1.4 Auto-Grader Dashboard | Live test-case breakdown badges (passed/failed/timeout) per submission | M2 | ORIGINAL_REQUEST §R1 |
| 5 | R1.5 Execution Metrics Display | Auto-grader display of RAM KB, runtime ms, and process exit code | M2 | ORIGINAL_REQUEST §R1 |
| 6 | R1.6 Manual Grade Override | Modal allowing instructors to adjust scores and provide written feedback | M2 | ORIGINAL_REQUEST §R1 |
| 7 | R1.7 Secure Exam Center | Fullscreen proctored flow, blur/tab-switch detection, warning alert strikes | M2 | ORIGINAL_REQUEST §R1 |
| 8 | R1.8 Exam Controls & Timer | Live countdown timer, question switcher, Monaco code editor, submission status | M2 | ORIGINAL_REQUEST §R1 |
| 9 | R1.9 Course Materials Drawer | Slide-out drawer for reference PDFs, starter code, syllabus, and uploads | M2 | ORIGINAL_REQUEST §R1 |
| 10 | R2.1 Responsive Multi-Pane Layout | 48px Activity Bar with collapsible left file tree | M3 | ORIGINAL_REQUEST §R2 |
| 11 | R2.2 Monaco Editor & Telemetry | Multi-tab Monaco editor with live cursor line/column telemetry | M3 | ORIGINAL_REQUEST §R2 |
| 12 | R2.3 Resizable Terminal Panel | xterm.js terminal with drag-to-resize handle and bottom/right layout toggle | M3 | ORIGINAL_REQUEST §R2 |
| 13 | R2.4 Hybrid Execution Switcher | Two-way toggle: Browser WASM (Instant/Free) vs Isolated Sandbox Pod | M3 | ORIGINAL_REQUEST §R2 |
| 14 | R2.5 Streaming Indicator Badges | Real-time status pipeline: Queued -> Compiling -> Running -> Streamed -> Exit Code | M3 | ORIGINAL_REQUEST §R2 |
| 15 | R2.6 Status Bar Polish | Git branch (main*), notification center, compiler version, UTF-8 encoding | M3 | ORIGINAL_REQUEST §R2 |
| 16 | R3.1 Real-Time Live Scoreboard | Animated rank shifts, category filters (Algo, PWN, Crypto, Reverse, Web), points deltas | M4 | ORIGINAL_REQUEST §R3 |
| 17 | R3.2 Dynamic CTF Challenge Portal | Target container launch status, flag submission (ACE{...}) with instant feedback | M4 | ORIGINAL_REQUEST §R3 |
| 18 | R3.3 CTF Terminal Console | Interactive terminal console directly connected to active target challenge | M4 | ORIGINAL_REQUEST §R3 |
| 19 | R3.4 Seminar Split Screen | Synchronized presentation slide deck alongside collaborative interactive Monaco editor | M4 | ORIGINAL_REQUEST §R3 |
| 20 | R3.5 HackerRank Mode | Algorithmic challenge list with difficulty filters, test preview, and live rank sync | M4 | ORIGINAL_REQUEST §R3 |
| 21 | R4.1 Rich SQLite Mock Seed Data | Pre-populated database with courses, modules, resources, exams, submissions, CTF targets | M1 | ORIGINAL_REQUEST §R4 |
| 22 | R4.2 Offline Interactive Rendering | Out-of-the-box local interactivity across all pages without live Kubernetes | M1, M2, M3, M4 | ORIGINAL_REQUEST §R4 |
| 23 | R4.3 Auto-Grader Memory & Metrics | Grader captures and serializes real RAM KB, runtime ms, and exit codes | M1 | ORIGINAL_REQUEST §R4 |
| 24 | AC.1 Frontend TypeScript Build | `npm run build` in `src/frontend-web` passes cleanly with 0 errors | All | ORIGINAL_REQUEST §Acceptance Criteria |
| 25 | AC.2 Gateway Endpoints & Mock Data | SQLite database and Gateway endpoints return rich data for all 3 pillars | M1 | ORIGINAL_REQUEST §Acceptance Criteria |
| 26 | AC.3 Classroom Hub Rendering | Course catalog, module hierarchy, announcements, assignments, gradebook render | M2 | ORIGINAL_REQUEST §Acceptance Criteria |
| 27 | AC.4 Auto-Grader Metrics Display | Auto-grader displays runtime in ms and memory in KB | M1, M2 | ORIGINAL_REQUEST §Acceptance Criteria |
| 28 | AC.5 Monaco & Terminal at /workspace | Monaco Editor and xterm.js render cleanly at /workspace | M3 | ORIGINAL_REQUEST §Acceptance Criteria |
| 29 | AC.6 Hybrid Execution Toggle | Toggle switches between Browser WASM and Sandboxed Pod | M3 | ORIGINAL_REQUEST §Acceptance Criteria |
| 30 | AC.7 HackerRank Mode Display | Challenge list with filters and live scoreboard | M4 | ORIGINAL_REQUEST §Acceptance Criteria |
| 31 | AC.8 CTF Mode & Flags | Target status displayed and flag submissions accepted | M4 | ORIGINAL_REQUEST §Acceptance Criteria |
| 32 | AC.9 Seminar Split-Screen | Split-screen presentation slides alongside collaborative editor | M4 | ORIGINAL_REQUEST §Acceptance Criteria |
| 33 | M5.1 E2E Test Suite 100% Pass | All requirement-driven E2E tests (Tiers 1-4) pass cleanly | M5 | ORIGINAL_REQUEST §Acceptance Criteria |
| 34 | M5.2 Adversarial Hardening (Tier 5) | Comprehensive edge cases, fuzzing, and stress tests pass with zero integrity flaws | M5 | ORIGINAL_REQUEST §Integrity |

---

## Milestones
| # | Name | Scope | Dependencies | Status |
|---|------|-------|-------------|--------|
| M1 | Local Emulation, Seed Data & Gateway Contracts | Seed SQLite with complete mock data across all 3 pillars (modules Units->Modules->Topics, resources, exams, submissions with RAM/time/exit codes, CTF targets, scoreboard). Update `grader_service.py` and `academic_router.py` to capture and return RAM in KB and exit codes. Implement `/api/v1/arena/*` Gateway endpoints. | none | IN_PROGRESS |
| M2 | Academic Classroom Hub (R1) | Role-based views (Admin/Faculty/Student) with 1-click demo switcher. Semester picker. Units->Modules->Topics hierarchy with syllabus drawer. Auto-grader dashboard with live test-case breakdown badges, metrics, and Manual Grade Override Modal. Fullscreen proctored Secure Exam Center with countdown timer and Monaco editor. Course Materials Drawer. | M1 | PLANNED |
| M3 | Dev Code-Workspace (R2) | 48px Activity bar with collapsible file tree. Resizable terminal panel with drag splitter and bottom/right layout toggle. Monaco cursor telemetry (`Ln X, Col Y`) in status bar. Prominent Hybrid Execution Switcher Toggle (WASM vs K8s Pod). Real-time WebSocket streaming indicator badges. Status bar polish. | M1 | PLANNED |
| M4 | Arena, Seminars & Live Competitions (R3) | Real-time live scoreboard with animated rank shifts, points delta badges, and category filters. Dynamic CTF challenge portal with target status, `ACE{...}` flag verification, and interactive xterm.js console. HackerRank challenge list mode. Split-screen seminar with slide deck and interactive Monaco editor runner. | M1 | PLANNED |
| M5 | Final Milestone: E2E Test Pass & Coverage Hardening | Phase 1: Pass 100% of requirement-driven E2E tests (Tiers 1-4) published in `TEST_READY.md`. Phase 2: Adversarial coverage hardening (Tier 5) with zero gaps and clean forensic audit. | M2, M3, M4 | PLANNED |

---

## Interface Contracts

### 1. Gateway ↔ Frontend: Academic & Auto-Grader
- `GET /api/v1/academic/teacher/courses/{id}/gradebook`:
  - Returns `course_id`, `assignments`, and `submissions`:
    ```json
    {
      "id": "sub-123",
      "assignment_id": "assign-1",
      "student_id": "student-1",
      "student_name": "Alice Smith",
      "status": "graded",
      "score": 95,
      "max_score": 100,
      "execution_time_ms": 142.5,
      "memory_usage_kb": 2560.0,
      "exit_code": 0,
      "test_cases_passed": 5,
      "test_cases_total": 5,
      "feedback": "All test cases passed cleanly"
    }
    ```
- `PATCH /api/v1/academic/teacher/submissions/{id}/grade`:
  - Body: `{"score": 98.0, "feedback": "Great work on edge cases"}`
  - Response: Updated submission object.

### 2. Gateway ↔ Frontend: Course Modules Hierarchy (Units -> Modules -> Topics)
- `GET /api/v1/academic/student/courses/{id}/modules`:
  - Returns hierarchical items with `level`: `"unit" | "module" | "topic"`, `title`, `description`, `parent_id`, `order_index`, `items`:
    ```json
    {
      "id": "unit-1",
      "title": "Unit 1: Foundations of Distributed Systems",
      "level": "unit",
      "order_index": 1,
      "modules": [
        {
          "id": "mod-1",
          "title": "Module 1.1: Clock Synchronization",
          "level": "module",
          "topics": [
            {"id": "top-1", "title": "Lamport Timestamps", "level": "topic", "type": "lesson"},
            {"id": "top-2", "title": "Vector Clocks Lab", "level": "topic", "type": "assignment"}
          ]
        }
      ]
    }
    ```

### 3. Gateway ↔ Frontend: Arena, CTF & Scoreboard
- `GET /api/v1/arena/challenges`:
  - Returns CTF and algorithmic challenges: `id`, `title`, `category` (`algo` | `pwn` | `crypto` | `reverse` | `web`), `points`, `difficulty`, `solved_count`, `target_status`.
- `POST /api/v1/arena/challenges/{id}/deploy`:
  - Returns `{"challenge_id": "...", "status": "active", "endpoint": "tcp://sandbox.ace.internal:9001", "port": 9001, "ttl_seconds": 3600}`.
- `POST /api/v1/arena/challenges/{id}/submit-flag`:
  - Body: `{"flag": "ACE{...}"}`
  - Response: `{"valid": true, "points_awarded": 250, "new_total": 1250, "message": "Flag captured successfully!"}`.
- `GET /api/v1/arena/scoreboard`:
  - Returns leaderboard: `rank`, `team_name`, `university`, `points`, `points_delta`, `solved_categories`, `rank_shift`.

### 4. Frontend Workspace Execution Switcher Contract
- `mode`: `"wasm"` vs `"sandbox"`
- If `"wasm"`: Pyodide in-browser runtime executed client-side, $0 credits.
- If `"sandbox"`: WebSocket `/ws/execute` sending payload `{"language": "cpp"|"python"|"rust"|"go"|"java"|"csharp", "code": "...", "stdin": "..."}`.
- Telemetry callback pipeline: `Queued` -> `Compiling` -> `Running` -> `Streamed stdout/stderr` -> `Exit code (0)`.

---

## Code Layout
- `src/frontend-web/`:
  - `src/components/`:
    - `CodeEditor.tsx` (Monaco editor with telemetry callback)
    - `Terminal.tsx` (xterm.js wrapper)
    - `CourseMaterialsDrawer.tsx` (Slide-out resources & uploads drawer)
    - `GradeOverrideModal.tsx` (Instructor manual grade override modal)
    - `Navbar.tsx` (Navigation with role preview switcher)
  - `src/pages/`:
    - `Login.tsx` (1-click role switcher buttons)
    - `Dashboard.tsx` (Classroom hub with role views and semester picker)
    - `CourseModulesPage.tsx` (Units -> Modules -> Topics hierarchy)
    - `GradebookPage.tsx` (Auto-grader metrics, test-case badges, override modal)
    - `ExamTakePage.tsx` (Fullscreen proctored exam center with Monaco code editor)
    - `Workspace.tsx` (48px activity bar, collapsible file tree, resizable terminal, WASM/K8s toggle, status bar)
    - `ArenaPage.tsx` (Scoreboard filters & rank shifts, CTF target deploy & flags, HackerRank mode, seminar split-screen)
  - `src/store/`:
    - `authStore.ts`, `courseStore.ts`, `catalogStore.ts`, `arenaStore.ts` (offline seed data fallbacks)
- `src/api-gateway/`:
  - `src/infrastructure/local_supabase_client.py` (SQLite seed data & PostgREST emulation)
  - `src/presentation/academic_router.py` (Academic endpoints with execution metrics)
  - `src/presentation/arena_router.py` (CTF, challenges, scoreboard endpoints)
  - `src/presentation/exam_router.py` (Proctored exams endpoints)
  - `src/use_cases/grader_service.py` (Local grader with RAM KB calculation)
  - `platform_local.db` (Local SQLite database)
- `tests/e2e/`:
  - Requirement-driven E2E test suites (Tiers 1-4).
