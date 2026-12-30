# Polyglot Platform (Ace 2.0) — Living SRS & Taskbook

> **Operational Directive**: This file is the single source of truth, functional specification (SRS), and operational execution matrix for the Ace 2.0 platform.
> **Execution Rule**: Pick exactly one sequential item at a time. Spawn at most 1–2 subagents (default to `flash` / `flash_lite`). Run automated verification tests before marking `[x]`. Keep token consumption minimal.

---

## 1. Architectural Guardrails & Operational Tool Box

| Pillar / Component | Route | Target Files | Engine / Sourcing |
| :--- | :--- | :--- | :--- |
| **Pillar 1: Classroom Hub** | `/`, `/teacher/courses/:id`, `/student/courses` | `ClassroomPage.tsx`, `TeacherCoursePage.tsx`, `GradebookPage.tsx`, `ExamTakePage.tsx` | REST API (`/api/v1/academic/*`) + SQLite fallback |
| **Pillar 2: Dev Workspace** | `/workspace` | `Workspace.tsx`, `CodeEditor.tsx`, `Terminal.tsx`, `workspaceStore.ts` | Monaco Editor + xterm.js + Pyodide WASM + WebSocket `/ws/execute` |
| **Pillar 3: Arena & Seminars** | `/arena` | `ArenaPage.tsx`, `arena_router.py`, `api.ts` | REST (`/api/v1/arena/*`) + target pods (`eci-sandboxes`) |
| **Local Emulation Layer** | Global | `local_supabase_client.py`, `platform_local.db` | PostgREST-compatible SQLite engine (`USE_LOCAL_DB=true`) |

### Subagent & Model Governance
- **Code Implementations**: `DeepCoder` on `flash` (Inherit workspace).
- **Security & Deep Diagnostics**: `DeepInvestigator` on `flash` or `pro`.
- **Read-Only Codebase Scans**: `research` on `flash_lite`.
- **Concurrency Limit**: **Max 2 active subagents**. Never spawn unconstrained swarms to prevent 429 quota exhaustion.

---

## 2. Milestone Execution Matrix & Living SRS

### Milestone 1: Local Emulation, Seed Data & Core Routing (Completed)
- [x] **M1.1**: PostgREST-compatible SQLite document engine with self-healing table sync (`local_supabase_client.py`).
  - *Verification*: `pytest src/api-gateway/tests` (31 passed).
- [x] **M1.2**: API Gateway Arena router (`arena_router.py`) supporting challenges, scoreboard, and flag submissions.
  - *Verification*: `pytest src/api-gateway/tests/test_arena_router.py` (11 passed).
- [x] **M1.3**: Grader process telemetry (RAM KB, runtime ms, exit code) in `grader_service.py`.
  - *Verification*: `pytest src/api-gateway/tests/test_grader_service.py` (7 passed).
- [x] **M1.4**: Comprehensive E2E test suite matrix (Tiers 1–4).
  - *Verification*: `pytest tests/e2e` (97 passed).

---

### Milestone 2: Dev Code-Workspace (Pillar 2)
- [x] **M2.1**: Monaco Editor real-time cursor telemetry (`Ln X, Col Y`) wired to status bar via `onCursorChange`.
  - *Verification*: `npm run build` in `src/frontend-web` (0 errors).
- [x] **M2.2**: Draggable terminal splitter handle with mouse-move listeners for dynamic resizing.
  - *Verification*: `npm run build` in `src/frontend-web` (0 errors).
- [x] **M2.3**: Visual execution pipeline stage badges (`Queued` ➔ `Compiling` ➔ `Running` ➔ `Exit Code`).
  - *Verification*: `npm run build` in `src/frontend-web` (0 errors).
- [x] **M2.4**: Multi-file tab state persistence & file rename/delete synchronization in `workspaceStore.ts`.
  - *Target*: `src/frontend-web/src/store/workspaceStore.ts`, `src/frontend-web/src/components/FileExplorer.tsx`.
  - *Model/Agent*: `DeepCoder` (`flash`).
  - *Verification*: `npm run build` (0 errors).
- [x] **M2.5**: Live WebSocket execution error boundary & auto-reconnect fallback to In-Browser WASM (Pyodide).
  - *Target*: `src/frontend-web/src/services/executionService.ts`.
  - *Model/Agent*: `DeepCoder` (`flash`).
  - *Verification*: `npm run build` (0 errors).

---

### Milestone 3: Arena, Seminars & CTF (Pillar 3)
- [x] **M3.1**: Arena Page REST wiring for challenge catalog and scoreboard with offline fallback.
  - *Verification*: `npm run build` in `src/frontend-web` (0 errors).
- [x] **M3.2**: Dynamic CTF target deployment and flag submission (`ACE{...}`) handling.
  - *Verification*: `pytest test_arena_router.py` + `npm run build`.
- [x] **M3.3**: Interactive WebShell/xterm.js bridge to active target pods in `ArenaPage.tsx`.
  - *Target*: `src/frontend-web/src/pages/ArenaPage.tsx`.
  - *Model/Agent*: `DeepCoder` (`flash`).
  - *Verification*: `npm run build` (0 errors).
- [x] **M3.4**: Seminar synchronized audience code runner (split-screen slide presenter + Monaco audience scratchpad).
  - *Target*: `src/frontend-web/src/pages/ArenaPage.tsx`.
  - *Model/Agent*: `DeepCoder` (`flash`).
  - *Verification*: `npm run build` (0 errors).

---

### Milestone 4: Academic Classroom Hub (Pillar 1)
- [x] **M4.1**: Proctored exam anti-cheat controls with tab-switch blur listeners and strike count badges in `ExamTakePage.tsx`.
  - *Verification*: `npm run build` in `src/frontend-web` (0 errors).
- [x] **M4.2**: Inline Manual Grade Override modal with written feedback submission in `GradebookPage.tsx`.
  - *Target*: `src/frontend-web/src/pages/GradebookPage.tsx`, `src/api-gateway/src/presentation/academic_router.py`.
  - *Model/Agent*: `DeepCoder` (`flash`).
  - *Verification*: `pytest tests/e2e` + `npm run build` (0 errors).
- [x] **M4.3**: Course Materials & Syllabus Drawer (file downloads, lecture slides, starter archives) in `TeacherCoursePage.tsx` and `StudentCourses.tsx`.
  - *Target*: `src/frontend-web/src/pages/TeacherCoursePage.tsx`, `src/frontend-web/src/pages/StudentCourses.tsx`.
  - *Model/Agent*: `DeepCoder` (`flash`).
  - *Verification*: `npm run build` (0 errors).
- [x] **M4.4**: Hierarchical module tree reordering & publishing toggle (Units ➔ Modules ➔ Topics) in `CourseModulesPage.tsx`.
  - *Target*: `src/frontend-web/src/pages/CourseModulesPage.tsx`.
  - *Model/Agent*: `DeepCoder` (`flash`).
  - *Verification*: `npm run build` (0 errors).

---

### Milestone 5: Academic-First Glass-Bento UI/UX Refactor
- [x] **T1.1**: Create `GoogleIcon.tsx` vector SVG system (academic, code, arena, waffle, terminal, status).
  - *Target*: `src/frontend-web/src/components/common/GoogleIcon.tsx`.
  - *Verification*: `npm run build` (0 errors).
- [x] **T1.2**: Create `GoogleNavBar.tsx` (Glass-morphic Google Classroom topbar with 9-dot Waffle menu).
  - *Target*: `src/frontend-web/src/components/common/GoogleNavBar.tsx`.
  - *Verification*: `npm run build` (0 errors).
- [x] **T2.1**: Refactor `Dashboard.tsx` with Glass-Bento Grid Layout (Hero Course, Compute Quota, Scratchpad, CTF, Exam).
  - *Target*: `src/frontend-web/src/pages/Dashboard.tsx`.
  - *Verification*: `npm run build` (0 errors).
- [x] **T2.2**: Refactor `TeacherCoursePage.tsx` with Google Classroom banner and 4-tab workflow (`Stream`, `Classwork`, `People`, `Grades`).
  - *Target*: `src/frontend-web/src/pages/TeacherCoursePage.tsx`.
  - *Verification*: `npm run build` (0 errors).
- [x] **T2.3**: Restructure role pages into `pages/admin/`, `pages/faculty/`, `pages/student/` and update `App.tsx`.
  - *Target*: `src/frontend-web/src/App.tsx`, `pages/`.
  - *Verification*: `npm run build` (0 errors).
- [x] **T3.1**: Refactor `Workspace.tsx` to inherit `GoogleNavBar` with classroom breadcrumbs & turn-in flow.
  - *Target*: `src/frontend-web/src/pages/Workspace.tsx`.
  - *Verification*: `npm run build` (0 errors).
- [x] **T4.1**: Refactor `ArenaPage.tsx` with Glass-Bento CTF cards and Google Slides keynote presenter.
  - *Target*: `src/frontend-web/src/pages/ArenaPage.tsx`.
  - *Verification*: `npm run build` (0 errors).
- [x] **T5.1**: Create `DEVELOPER_GUIDE.md` documenting the modular architecture and extension guidelines.
  - *Target*: `src/frontend-web/DEVELOPER_GUIDE.md`.
  - *Verification*: Markdown validation.
- [x] **T5.2**: Full End-to-End Test Suite & Build Verification.
  - *Verification*: `npm run build` (0 errors) + `pytest tests/e2e` (97 passed).

---

### Milestone 6: Full Observability, Metrics & Audit Matrix (Phases 1–4)
- [x] **M6.1 (Phase 1)**: Prometheus scrape configuration (`docker/obs/prometheus.yml`) & SLO alert rules (`docker/obs/alerts.yml`).
  - *Target*: `docker/obs/prometheus.yml`, `docker/obs/alerts.yml`.
  - *Squad*: `devops-sq4` + `agency-sre`.
- [x] **M6.2 (Phase 1)**: API Gateway Prometheus instrumentation (HTTP status, active WebSockets, grader latency histogram, blur strikes) in `metrics_router.py`.
  - *Target*: `src/api-gateway/src/presentation/metrics_router.py`, `src/api-gateway/tests/test_metrics_router.py`.
  - *Squad*: `bknd-sq2`.
- [x] **M6.3 (Phase 2)**: Database audit log schema & academic audit router (`audit_router.py`) for exam strikes, manual grade overrides, and credit adjustments.
  - *Target*: `src/api-gateway/src/presentation/audit_router.py`, `src/api-gateway/src/main.py`.
  - *Squad*: `db-sq1` + `agency-security-engineer`.
- [x] **M6.4 (Phase 3)**: Frontend University Admin Observability & Audit Center (`AdminObservabilityPage.tsx`) with Glass-Bento telemetry cards.
  - *Target*: `src/frontend-web/src/pages/admin/AdminObservabilityPage.tsx`, `src/frontend-web/src/pages/admin/index.ts`, `src/frontend-web/src/App.tsx`.
  - *Squad*: `frntnd-sq3`.
- [x] **M6.5 (Phase 4)**: End-to-End Test Suite & Build Verification for Observability & Audit matrix.
  - *Target*: `pytest tests/e2e`, `pytest src/api-gateway/tests`, `npm run build`.
  - *Squad*: `clvl`.

---

## 3. Operational Workflow Commands

When interacting with Antigravity, use these simple keywords:

1. **`"Next"`**:
   - Reads the next unchecked item `[ ]` in section 2.
   - Spawns at most 1 worker on `flash`.
   - Executes the change, runs automated verification, marks `[x]`, and reports back.
2. **`"Do M2.4"`** (or any specific task ID):
   - Immediately focuses on that specific task without doing any out-of-scope work.
3. **`"Status"`**:
   - Prints a 4-line summary of completed vs remaining items.
