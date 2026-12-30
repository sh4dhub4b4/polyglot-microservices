# Original User Request

## 2026-10-11T15:49:38Z

Build, wire up, and verify the complete Polyglot Microservices Platform (Ace 2.0 / Academic Cloud) ecosystem across its 3 core pillars:
1. Academic Classroom Hub (Google Classroom / Canvas clone)
2. Dev Code-Workspace (VS Code / Cloud IDE hybrid)
3. Arena, Seminars & Live Competitions (HackerRank / TryHackMe / Skype hybrid)

Working directory: e:\Cores of ACE\polyglot-microservices-platform
Integrity mode: development

Requirements:
R1. Academic Classroom Hub:
- Role-based views: University Admin, Faculty, and Student.
- Course offerings, semester picker, syllabus & hierarchical module breakdown (Units -> Modules -> Topics).
- Assignment auto-grader dashboard: live test-case breakdowns (passed/failed/timeout), execution metrics (RAM KB, runtime ms, exit code), manual grade override modal.
- Secure Exam Center: fullscreen proctored test-taking flow, live countdown timer, question switcher, real-time submission status.
- Course Materials: resource uploads and external links drawer.

R2. Dev Code-Workspace:
- Multi-pane responsive layout: 48px Activity Bar, Collapsible File Tree (left), Monaco Editor with multi-tab support and line/col telemetry (center), Resizable I/O & Terminal panel with xterm.js (bottom/right).
- Hybrid Execution switcher toggle: "Browser WASM (Instant/Free)" vs "Isolated K8s Sandbox (C++, Python, Rust, Go, JVM, .NET)".
- Real-time WebSocket streaming indicators: Queued -> Compiling -> Running -> Streamed Stdout/Stderr -> Exit code badge.
- Status bar showing Git branch (main*), notification center, compiler version, and UTF-8 encoding.

R3. Arena, Seminars & Live Competitions:
- Real-time live scoreboard with animated rank shifts, points delta, and category filters (Algo, PWN, Crypto, Reverse, Web).
- Dynamic CTF challenge portal: target container launch status, flag submission input (ACE{...}) with instant feedback, terminal console directly connected to vulnerable targets.
- Seminar / Presentation split screen: synchronized presentation slide deck/stream on one side, interactive code sandbox on the other.

R4. Local Emulation & Mock Seed Data:
- Pre-populate rich mock seed data across all 3 pillars in the local environment and SQLite database (USE_LOCAL_DB=true).
- Ensure all pages and features render interactively out of the box without requiring live Kubernetes clusters.

Acceptance Criteria:
- Frontend builds cleanly with zero TypeScript errors (npm run build in src/frontend-web).
- Local SQLite database and API Gateway endpoints return rich mock data for courses, modules, assignments, problems, and CTF targets.
- Course catalog, module hierarchy, announcement stream, assignment submitter, and gradebook render with sample data.
- Auto-grader displays runtime in ms and memory in KB.
- Monaco Editor and terminal render cleanly at /workspace.
- Hybrid execution toggle switches between Browser WASM and Sandboxed Pod.
- HackerRank mode displays challenge list with filters and live scoreboard.
- CTF mode displays target status and accepts flag submissions.
- Seminar mode displays split-screen presenter slides alongside collaborative editor.
