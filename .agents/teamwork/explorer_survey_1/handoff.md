# Frontend Architecture & UI Features — Survey Report

**Explorer**: Survey Explorer 1 (Frontend Architecture & UI Specialist)  
**Target Directory**: `src/frontend-web`  
**Date**: 2026-10-11  
**Status**: Comprehensive Survey Complete  

---

## 1. Observation

### 1.1 Architecture & Build Verification
* **Location**: `src/frontend-web`
* **Build Command**: `npm run build` (`tsc -b && vite build`)
* **Tool Command Execution**:
  ```text
  > frontend-web@0.0.0 build
  > tsc -b && vite build

  vite v8.0.16 building client environment for production...
  transforming...✓ 70 modules transformed.
  rendering chunks...
  computing gzip size...
  dist/index.html                   0.54 kB │ gzip:   0.34 kB
  dist/assets/index-BzW8-vFA.css   50.96 kB │ gzip:   9.53 kB
  dist/assets/index-Dp8yLDLA.js   752.32 kB │ gzip: 197.57 kB
  ✓ built in 2.13s
  ```
  **Result**: Exit code `0`. Zero TypeScript compilation errors. Build succeeds cleanly.

* **Stack & Dependencies (`package.json`)**:
  - React 19.2.6 & React-DOM 19.2.6
  - TypeScript 6.0.2 (`target: es2023`, `moduleResolution: bundler`, `allowImportingTsExtensions: true`)
  - Vite 8.0.12 with `@vitejs/plugin-react`
  - TailwindCSS 4 (`@tailwindcss/vite` 4.0.0, `@import "tailwindcss";` in `src/index.css`)
  - Monaco Editor: `@monaco-editor/react` (latest)
  - Terminal: `@xterm/xterm` (latest) and `@xterm/addon-fit` (latest)
  - Routing: `react-router-dom` 7.1.5
  - State Management: `zustand` (latest)
  - In-Browser WASM: Pyodide loaded via CDN script in `index.html` line 8 (`https://cdn.jsdelivr.net/pyodide/v0.24.1/full/pyodide.js`)

* **Routing Configuration (`src/frontend-web/src/App.tsx`)**:
  - 18 routes configured with `ProtectedRoute` gating:
    - `/login`: `Login.tsx`
    - `/`: `Dashboard.tsx`
    - `/workspace`: `Workspace.tsx`
    - `/catalog`: `CatalogPage.tsx`
    - `/admin/semesters`: `SemesterManage.tsx`
    - `/teacher/courses/:courseId/gradebook`: `GradebookPage.tsx`
    - `/admin`: `AdminDashboard.tsx`
    - `/student/courses`: `StudentCourses.tsx`
    - `/teacher/courses/:courseId`: `TeacherCoursePage.tsx`
    - `/teacher/courses/:courseId/modules`: `CourseModulesPage.tsx`
    - `/student/grades`: `StudentGradesPage.tsx`
    - `/student/progress`: `StudentProgressPage.tsx`
    - `/teacher/progress`: `FacultyProgressPage.tsx`
    - `/exams`: `ExamListPage.tsx`
    - `/teacher/exams/new`: `ExamCreatePage.tsx`
    - `/teacher/exams/:examId/results`: `ExamResultsPage.tsx`
    - `/student/exams/:examId/take`: `ExamTakePage.tsx`
    - `/student/exams/:examId/results`: `ExamResultsPage.tsx`
    - `/arena`: `ArenaPage.tsx`

---

### 1.2 Pillar-by-Pillar Codebase Audit

#### Pillar 1: Academic Classroom Hub (R1)
1. **Role-Based Views**:
   - `src/frontend-web/src/store/authStore.ts`: Role stored as string (`admin`, `faculty`, `student`).
   - `src/frontend-web/src/pages/Dashboard.tsx`: Conditional buttons for faculty (`+ Create class`) vs student (`+ Join class`). Card click navigates faculty to `/teacher/courses/:courseId` but sends student to `/workspace` (lines 422, 438, 513).
   - `src/frontend-web/src/pages/Login.tsx`: Only standard email/password input. No 1-click role switcher buttons (`admin@polyglot.edu`, `faculty@polyglot.edu`, `student@polyglot.edu`).
2. **Semester Picker**:
   - `src/frontend-web/src/pages/Dashboard.tsx` lines 339-351: Dropdown `<select value={selectedSemesterFilter}>` filtering displayed course cards in-memory.
   - `src/frontend-web/src/pages/SemesterManage.tsx`: CRUD for semesters (`name`, `start_date`, `end_date`).
3. **Syllabus & Module Hierarchy (Units -> Modules -> Topics)**:
   - `src/frontend-web/src/pages/CourseModulesPage.tsx` lines 98-119: Modules rendered with indentation `style={{ marginLeft: depth * 24 }}` based on `parent_id`.
   - **Gap**: Modules use generic content types (`lesson`, `quiz`, `assignment`, `resource`). There is NO explicit "Units -> Modules -> Topics" structural badge/hierarchy, and no dedicated visual Course Syllabus breakdown view.
4. **Auto-Grader Dashboard**:
   - `src/frontend-web/src/pages/GradebookPage.tsx` lines 179-184: Displays `execution_time_ms` and `memory_usage_kb`.
   - **Gaps**:
     - No live test-case breakdowns (Passed / Failed / Timeout badges per test case).
     - No exit code badge (`exit: 0`, `exit: 137 [OOM]`, `exit: 139 [SIGSEGV]`).
     - No manual grade override modal (professors cannot click a submission to override marks or write feedback).
5. **Secure Exam Center**:
   - `src/frontend-web/src/pages/ExamTakePage.tsx` lines 24-37, lines 117-128: Countdown timer (`timeLeft`) and question switcher (`questions.map`).
   - **Gaps**:
     - No fullscreen proctored flow (no `document.documentElement.requestFullscreen()`, no `fullscreenchange` or `visibilitychange` window blur detection or strike warnings).
     - Code input uses a basic HTML `<textarea>` (lines 163-169) instead of Monaco Editor.
6. **Course Materials & Resource Uploads Drawer**:
   - `src/frontend-web/src/pages/TeacherCoursePage.tsx` lines 681-701: Resources rendered inside Classwork tab.
   - **Gap**: Missing a dedicated slide-out drawer accessible from both dashboard and course views, and only accepts URL strings (no mock file upload dropzone).

---

#### Pillar 2: Dev Code-Workspace (R2)
1. **Activity Bar & File Tree**:
   - `src/frontend-web/src/pages/Workspace.tsx` lines 196-266: 48px Activity Bar (`w-12 = 48px`) with Explorer, Search, Git, Extensions, Settings.
   - `src/frontend-web/src/pages/Workspace.tsx` lines 268-300: Sidebar is hardcoded `w-60` (`240px`).
   - **Gap**: Clicking Explorer does NOT toggle or collapse the sidebar.
2. **Monaco Editor with Multi-Tab & Telemetry**:
   - `src/frontend-web/src/components/CodeEditor.tsx`: Uses `@monaco-editor/react` with `vs-dark`.
   - `src/frontend-web/src/pages/Workspace.tsx` lines 305-325: Multi-tab support via `files.map`.
   - **Gap**: Line 32 has static `const [cursorPos] = useState({ line: 1, col: 1 });`. Telemetry (`Ln 1, Col 1`) is never updated when typing or moving cursor.
3. **Resizable Terminal Panel & xterm.js**:
   - `src/frontend-web/src/components/Terminal.tsx`: `@xterm/xterm` with `@xterm/addon-fit`.
   - `src/frontend-web/src/pages/Workspace.tsx` line 337: Panel is hardcoded `h-64` (`256px`).
   - **Gap**: No resize handle / drag splitter, no toggle between bottom and right split.
4. **Hybrid Execution Switcher Toggle**:
   - `src/frontend-web/src/pages/Workspace.tsx` lines 135-145: Single dropdown `<select>` combining WASM and K8s options (`cpp-basic`, `python-ds`, `go-sys`, `rust-sys`, `node-js`, `python-wasm`).
   - **Gap**: Lacks prominent two-way toggle switch ("Browser WASM [Instant/Free]" vs "Isolated K8s Sandbox [C++, Python, Rust, Go, JVM, .NET]") with credit cost badge.
5. **Real-Time WebSocket Streaming Indicators**:
   - `src/frontend-web/src/services/executionService.ts` lines 46-75: Emits WebSocket callbacks (`queued`, `executing`, `stdout`, `stderr`, `completed`, `error`).
   - `src/frontend-web/src/pages/Workspace.tsx` lines 45-57: Appends ANSI text to terminal output.
   - **Gap**: Lacks a visual breadcrumb/badge bar showing: `Queued` -> `Compiling` -> `Running` -> `Streamed Stdout/Stderr` -> `Exit Code Badge`.
6. **Status Bar**:
   - `src/frontend-web/src/pages/Workspace.tsx` lines 443-473: 22px bar (`h-6 = 24px`) with `main*`, `UTF-8`. Needs dynamic cursor telemetry, compiler version (`GCC 13.2` / `Python 3.11`), and notification center.

---

#### Pillar 3: Arena, Seminars & Live Competitions (R3)
1. **Live Scoreboard**:
   - `src/frontend-web/src/pages/ArenaPage.tsx` lines 73-79, 370-419: Table showing 5 teams with static ranks and trend arrows.
   - **Gaps**:
     - No category filters (Algo, PWN, Crypto, Reverse, Web).
     - No animated rank shifts (CSS transitions when positions change).
     - No points delta badges (`+150 pts`, etc.).
2. **CTF Challenge Portal**:
   - `src/frontend-web/src/pages/ArenaPage.tsx` lines 28-71, 205-366: 4 CTF targets, launch button triggering simulated provisioning, flag validation accepting `ACE{...}` format.
   - **Gaps**: Target console (lines 351-358) is a simple scrollable `<div>` of strings, NOT an interactive xterm.js terminal instance connected to the target.
   - Missing dedicated "HackerRank Mode" with algorithmic challenge list and automated submission test suite.
3. **Seminar / Presentation Split Screen**:
   - `src/frontend-web/src/pages/ArenaPage.tsx` lines 422-517: 5 keynote slides with next/prev controls on left; plain `<textarea>` scratchpad on right with button navigating to `/workspace`.
   - **Gap**: Scratchpad is a basic `<textarea>` rather than an embedded Monaco Editor, and lacks in-page execution output.

---

#### Pillar 4: Local Emulation & Mock Seed Data (R4)
1. **SQLite Database Seed Data**:
   - `src/api-gateway/src/infrastructure/local_supabase_client.py` lines 223-412 seeds rich mock data:
     - Tenant: Polyglot University
     - Users: `admin@polyglot.edu` (pw: `Admin123!`), `faculty@polyglot.edu` (pw: `Faculty123!`), `student@polyglot.edu` (pw: `Student123!`)
     - Semesters: Fall 2026, Spring 2026
     - Courses: CSE 4101 (Distributed Systems), CSE 3205 (Operating Systems), SEC 5302 (Offensive Security)
     - Offerings, enrollments, assignments, announcements
2. **Frontend Offline Fallback**:
   - **Gap**: If API gateway is offline or network fails, frontend shows errors/empty states (`src/frontend-web/src/store/courseStore.ts` line 69).
   - **Gap**: `src/frontend-web/src/pages/Login.tsx` lacks 1-click Quick Login buttons for the seeded accounts.

---

## 2. Logic Chain

1. **Premise 1 (Build Integrity)**: `npm run build` succeeds cleanly with zero TypeScript errors. Thus, all existing components, type definitions, and dependencies are structurally valid.
2. **Premise 2 (R1 Requirements)**: R1 specifies role-based views (Admin, Faculty, Student), semester picker, syllabus & hierarchical module breakdown (Units -> Modules -> Topics), auto-grader dashboard with live test-case breakdowns and RAM/runtime/exit code metrics, manual grade override modal, secure exam center with fullscreen proctored flow, and course materials drawer.
   - *Inference*: Existing codebase contains foundations (`Dashboard.tsx`, `TeacherCoursePage.tsx`, `CourseModulesPage.tsx`, `GradebookPage.tsx`, `ExamTakePage.tsx`), but lacks:
     - Explicit Unit -> Module -> Topic visual taxonomy
     - Live test-case breakdown badges (Passed/Failed/Timeout)
     - Exit code badges
     - Manual grade override modal
     - Fullscreen proctored lifecycle and tab-switch warning
     - Materials slide-out drawer
3. **Premise 3 (R2 Requirements)**: R2 specifies a 48px activity bar, collapsible file tree, Monaco editor with multi-tab & line/col telemetry, resizable xterm terminal panel, hybrid execution toggle (WASM vs Pod), real-time WebSocket streaming indicators, and status bar.
   - *Inference*: `Workspace.tsx` has the 48px bar and Monaco/xterm, but:
     - Sidebar is fixed and cannot be collapsed
     - Terminal panel is fixed height (`h-64`) without drag resizing
     - Cursor telemetry is hardcoded static state
     - Execution switcher is a dropdown rather than a prominent two-way toggle
     - Real-time WebSocket states are printed as terminal text rather than displayed as visual pipeline status badges
4. **Premise 4 (R3 Requirements)**: R3 specifies a live scoreboard with animated rank shifts, points delta, category filters; CTF portal with target status, `ACE{...}` flag submission, interactive terminal console; seminar split screen with synchronized slides and collaborative editor.
   - *Inference*: `ArenaPage.tsx` contains the 3 tabs, but:
     - Scoreboard lacks category filters, animated rank shifts, and points delta
     - CTF target console is a static `<div>` log rather than interactive xterm
     - Seminar split screen uses a `<textarea>` instead of an interactive Monaco editor with runner
5. **Premise 5 (R4 Requirements)**: R4 specifies rich local seed data and offline interactive rendering out of the box.
   - *Inference*: While the backend has extensive SQLite seed data in `local_supabase_client.py`, the frontend currently fails to render data if the backend is offline. Adding 1-click demo login buttons and offline fallback data in frontend stores guarantees 100% interactive rendering regardless of backend status.

---

## 3. Caveats

* **No Caveats on Build Status**: The build status was directly executed and verified synchronously via Vite/TSC compiler.
* **Network Independence**: The in-browser WASM engine relies on CDN loading of Pyodide via `<script>` tag in `index.html`. In an entirely air-gapped environment without internet access, local WASM fallback bundles would be preferred.

---

## 4. Conclusion & Required Modifications

The frontend architecture is modern (React 19 + TypeScript + Tailwind 4 + Vite 8 + Zustand) and builds cleanly with **0 errors**. However, several specific UI features and interaction states from requirements R1, R2, R3, R4 are currently missing or partially implemented.

### Exact File-by-File Modification Roadmap:

| Target File | Required Enhancements | Requirement |
|---|---|---|
| `src/frontend-web/src/pages/Login.tsx` | Add 1-click demo login buttons for **Admin**, **Faculty**, and **Student** using seeded credentials. | R1, R4 |
| `src/frontend-web/src/pages/Dashboard.tsx` | Add role preview switcher in header, ensure student course click opens rich student course view, wire Course Materials drawer. | R1 |
| `src/frontend-web/src/pages/CourseModulesPage.tsx` | Refactor hierarchy display to explicitly show **Units -> Modules -> Topics** with badges and syllabus drawer. | R1 |
| `src/frontend-web/src/pages/GradebookPage.tsx` | Add **Manual Grade Override Modal**, test-case breakdown badges (Passed/Failed/Timeout), and exit code badge. | R1 |
| `src/frontend-web/src/pages/ExamTakePage.tsx` | Add **Fullscreen proctored flow** (`requestFullscreen()`, blur/tab-switch detection, warning alert), replace textarea with Monaco Editor. | R1 |
| `src/frontend-web/src/components/CourseMaterialsDrawer.tsx` | **Create new component**: slide-out drawer for reference materials, syllabi, external links, and mock file uploader. | R1 |
| `src/frontend-web/src/pages/Workspace.tsx` | 1) Make file explorer collapsible via Activity Bar toggle.<br>2) Add resizable drag splitter to terminal panel.<br>3) Wire cursor telemetry (`Ln X, Col Y`) to Monaco cursor events.<br>4) Add **Hybrid Execution Switcher Toggle** (Browser WASM vs Isolated Pod) with credit cost badge.<br>5) Add **Real-time WebSocket streaming indicator badges** (Queued -> Compiling -> Running -> Streamed -> Exit Code). | R2 |
| `src/frontend-web/src/components/CodeEditor.tsx` | Add `onCursorChange` callback prop to propagate line/column telemetry to status bar. | R2 |
| `src/frontend-web/src/pages/ArenaPage.tsx` | 1) Add category filters (Algo, PWN, Crypto, Reverse, Web) & animated rank shifts & points delta on Scoreboard.<br>2) Connect CTF target console to interactive xterm instance.<br>3) Add HackerRank mode tab.<br>4) Replace seminar scratchpad with Monaco Editor and live runner. | R3 |
| `src/frontend-web/src/store/courseStore.ts` & `catalogStore.ts` | Add offline fallback seed data when API is unreachable so all pages render interactively out of the box. | R4 |

---

## 5. Verification Method

To independently verify all findings and test subsequent implementations:

1. **Verify TypeScript & Vite Production Build**:
   ```powershell
   cd "e:\Cores of ACE\polyglot-microservices-platform\src\frontend-web"
   npm run build
   ```
   *Expected outcome*: Exit code 0, 0 errors, bundle generated in `dist/`.

2. **Verify Frontend Dev Server**:
   ```powershell
   cd "e:\Cores of ACE\polyglot-microservices-platform\src\frontend-web"
   npm run dev
   ```
   *Inspect routes in browser*:
   - `http://localhost:5173/login`: Test 1-click role logins.
   - `http://localhost:5173/`: Verify Classroom Hub with semester picker and course cards.
   - `http://localhost:5173/workspace`: Verify 48px activity bar, collapsible file tree, Monaco editor, resizable terminal, WASM/K8s toggle, streaming indicators.
   - `http://localhost:5173/arena`: Verify Scoreboard category filters, CTF flag submission (`ACE{...}`), and Seminar split-screen.
   - `http://localhost:5173/student/exams/1/take`: Verify fullscreen proctored test flow and countdown timer.
   - `http://localhost:5173/teacher/courses/1/gradebook`: Verify test-case breakdowns and manual grade override modal.

3. **Invalidation Conditions**:
   - If `npm run build` fails with TypeScript errors, this report is invalidated.
   - If any page crashes or fails to render interactively without a live K8s cluster, this report is invalidated.
