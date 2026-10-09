# Polyglot Sprint Sync

This file coordinates the main `Architect` (Gemini) and the `Executor` (OpenCode) sessions. 
It is a hand-off ledger, not a replacement for the roadmap.

## Authority
- `ROADMAP_SOURCE_OF_TRUTH.md` is authoritative for global phase progress.
- This file is authoritative ONLY for delegated-task ownership, chunks, and pass-back notes.
- OpenCode MUST read this file before acting.

## Current Handoff
- **Parent task:** POLY-RESTART-01: Phase 3/4 Gap Stabilization & Local Verification
- **Status:** active
- **Constraints:** Zero code breakage; verify builds and runtime paths; ensure clean SQL DDL & local execution options.

## Active Chunks (OpenCode Area)
- [x] Chunk 1: Frontend compilation & route repair (`App.tsx`, `Dashboard.tsx`, unused TS vars cleaned). Verified with `tsc -b && vite build` (clean 0 errors).
- [x] Chunk 2: Full SQL DDL harmonization (`scripts/seed_supabase.sql`, `scripts/create_tables.sql`, `PROGRESS.md`). All tables & columns for Exams, Modules, Resources, and Metrics synchronized.
- [x] Chunk 3: Local code verification engine (`local_executor.py`, `grader_service.py`). C++ and Python compilers verified passing hidden test-cases.
- [ ] Chunk 4: Multi-tenant E2E session validation & database provider connection testing.

## Pass-Back (OpenCode Area)
- **Artifacts Changed:**
  - `src/frontend-web/src/App.tsx` (restored 4 missing exam route imports)
  - `src/frontend-web/src/pages/Dashboard.tsx` (added direct navigation buttons for Exams, Catalog, and Progress)
  - `src/frontend-web/src/pages/StudentCourses.tsx` & `TeacherCoursePage.tsx` (cleaned unused TypeScript variables for clean strict build)
  - `scripts/gen_sql.py` & `scripts/seed_supabase.sql` (added full tables for exams, exam_questions, exam_sessions, exam_submissions, course_modules, course_resources, and submission metrics)
  - `PROGRESS.md` (aligned foreign key column naming `faculty_id`)
  - `sprint_sync.md` (activated handoff)
- **Verification Details:**
  - `npm run build` executed cleanly in `src/frontend-web` with 0 TypeScript/Vite errors (generated 712KB production asset bundle).
  - C++ (GCC 13.3.0) and Python (3.14.3) local execution and hidden test-case grading verified 100% operational.
  - JWT token generation, cryptographic signing, and role verification validated.
- **Resume point for Architect:** Next step is executing live database migrations and spinning up user services via `start.ps1`.
