# Build Progress — Gap Closure Phases

> **AUTO-REFERENCE FILE** — Read this at session start to know exactly where we are.
> Updated automatically after each phase completion.

## Current State (2026-07-22)

| Phase | Status | Backend | Frontend | Verified |
|-------|--------|---------|----------|----------|
| POLY-006: Exam System | DONE | 17 endpoints | 4 pages | tsc+vite clean |
| POLY-007: Enhanced Metrics | DONE | grader+router updated | GradebookPage updated | tsc+vite clean |
| POLY-008: Course Modules | DONE | 5 endpoints | 2 pages+tabs | tsc+vite clean |
| POLY-009: Progress Tracker | DONE | 3 endpoints | 2 pages | tsc+vite clean |
| POLY-010: Advanced Analytics | DONE | 2 endpoints | GradebookPage enhanced | tsc+vite clean |
| POLY-011: Resources & Files | DONE | 4 endpoints | TeacherCoursePage tab | tsc+vite clean |

**All 6 phases built. tsc --noEmit clean. vite build clean (693KB).**
**Supabase SQL still needs to be run by user.**

## Supabase Tables Required

Run these in Supabase SQL Editor when ready:

```sql
-- POLY-006: Exam System
CREATE TABLE IF NOT EXISTS exams (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    course_offering_id UUID NOT NULL REFERENCES course_offerings(id),
    faculty_id UUID NOT NULL REFERENCES users(id),
    title VARCHAR(300) NOT NULL,
    description TEXT,
    status VARCHAR(50) NOT NULL DEFAULT 'draft',
    start_time TIMESTAMPTZ,
    end_time TIMESTAMPTZ,
    configuration JSONB DEFAULT '{}',
    max_attempts INTEGER DEFAULT 1,
    shuffle_questions BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ
);

CREATE TABLE IF NOT EXISTS exam_questions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    exam_id UUID NOT NULL REFERENCES exams(id) ON DELETE CASCADE,
    title VARCHAR(300) NOT NULL,
    description TEXT,
    language VARCHAR(50) NOT NULL DEFAULT 'cpp-basic',
    max_marks FLOAT DEFAULT 100.0,
    sort_order INTEGER DEFAULT 0,
    hidden_test_cases TEXT,
    starter_code TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS exam_sessions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    exam_id UUID NOT NULL REFERENCES exams(id),
    student_id UUID NOT NULL REFERENCES users(id),
    status VARCHAR(50) NOT NULL DEFAULT 'in_progress',
    started_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    submitted_at TIMESTAMPTZ,
    paused_at TIMESTAMPTZ,
    total_marks FLOAT DEFAULT 0,
    UNIQUE(exam_id, student_id)
);

CREATE TABLE IF NOT EXISTS exam_submissions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id UUID NOT NULL REFERENCES exam_sessions(id) ON DELETE CASCADE,
    question_id UUID NOT NULL REFERENCES exam_questions(id),
    student_id UUID NOT NULL REFERENCES users(id),
    source_code TEXT NOT NULL,
    language VARCHAR(50) NOT NULL,
    status VARCHAR(50) NOT NULL DEFAULT 'pending',
    tests_passed INTEGER DEFAULT 0,
    tests_total INTEGER DEFAULT 0,
    marks_awarded FLOAT DEFAULT 0,
    execution_time_ms FLOAT,
    memory_usage_kb FLOAT,
    stdout TEXT,
    stderr TEXT,
    grader_feedback TEXT,
    submitted_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- POLY-007: Enhanced Submission Metrics (ALTER existing table)
ALTER TABLE submissions ADD COLUMN IF NOT EXISTS execution_time_ms FLOAT;
ALTER TABLE submissions ADD COLUMN IF NOT EXISTS memory_usage_kb FLOAT;
ALTER TABLE submissions ADD COLUMN IF NOT EXISTS exit_code INTEGER;

-- POLY-008: Course Modules
CREATE TABLE IF NOT EXISTS course_modules (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    course_offering_id UUID NOT NULL REFERENCES course_offerings(id) ON DELETE CASCADE,
    parent_id UUID REFERENCES course_modules(id) ON DELETE CASCADE,
    title VARCHAR(300) NOT NULL,
    description TEXT,
    content_type VARCHAR(50) NOT NULL DEFAULT 'lesson',
    sort_order INTEGER DEFAULT 0,
    content JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ
);

-- POLY-011: Resources & Files
CREATE TABLE IF NOT EXISTS course_resources (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    course_offering_id UUID NOT NULL REFERENCES course_offerings(id) ON DELETE CASCADE,
    uploaded_by UUID NOT NULL REFERENCES users(id),
    title VARCHAR(300) NOT NULL,
    file_type VARCHAR(50) NOT NULL,
    file_url TEXT NOT NULL,
    file_size_bytes BIGINT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
```

## New Files Created Per Phase

### POLY-006: Exam System
- [x] `src/api-gateway/src/presentation/exam_router.py`
- [x] `src/frontend-web/src/pages/ExamListPage.tsx`
- [x] `src/frontend-web/src/pages/ExamCreatePage.tsx`
- [x] `src/frontend-web/src/pages/ExamTakePage.tsx`
- [x] `src/frontend-web/src/pages/ExamResultsPage.tsx`

### POLY-008: Course Modules
- [x] `src/frontend-web/src/pages/CourseModulesPage.tsx`

### POLY-009: Progress Tracker
- [x] `src/frontend-web/src/pages/StudentProgressPage.tsx`
- [x] `src/frontend-web/src/pages/FacultyProgressPage.tsx`

### POLY-011: Resources
- [x] TeacherCoursePage Resources tab added

## Modified Files Per Phase

### POLY-006
- [x] `src/api-gateway/src/infrastructure/orm_models.py` — ExamStatus, ExamSessionStatus enums
- [x] `src/api-gateway/src/main.py` — register exam_router
- [x] `src/frontend-web/src/services/api.ts` — 16 exam API methods
- [x] `src/frontend-web/src/App.tsx` — 5 exam routes
- [x] `src/frontend-web/src/pages/Dashboard.tsx` — Exams card

### POLY-007
- [x] `src/api-gateway/src/use_cases/grader_service.py` — execution_time_ms, memory_usage_kb, exit_code
- [x] `src/api-gateway/src/presentation/academic_router.py` — store/expose metrics
- [x] `src/frontend-web/src/pages/GradebookPage.tsx` — show metrics

### POLY-008
- [x] `src/api-gateway/src/presentation/academic_router.py` — 5 module endpoints
- [x] `src/frontend-web/src/services/api.ts` — 5 module API methods
- [x] `src/frontend-web/src/App.tsx` — module route
- [x] `src/frontend-web/src/pages/TeacherCoursePage.tsx` — Modules tab

### POLY-009
- [x] `src/api-gateway/src/presentation/academic_router.py` — 3 progress endpoints
- [x] `src/frontend-web/src/services/api.ts` — 3 progress API methods
- [x] `src/frontend-web/src/App.tsx` — 2 progress routes
- [x] `src/frontend-web/src/pages/Dashboard.tsx` — progress cards

### POLY-010
- [x] `src/api-gateway/src/presentation/academic_router.py` — 2 analytics endpoints
- [x] `src/frontend-web/src/services/api.ts` — 2 analytics API methods
- [x] `src/frontend-web/src/pages/TeacherCoursePage.tsx` — Progress tab

### POLY-011
- [x] `src/api-gateway/src/presentation/academic_router.py` — 4 resource endpoints
- [x] `src/frontend-web/src/services/api.ts` — 4 resource API methods
- [x] `src/frontend-web/src/pages/TeacherCoursePage.tsx` — Resources tab

## Rollback Notes
- All new tables are additive (no changes to existing tables except POLY-007 ALTERs)
- POLY-007 ALTERs are safe (ADD COLUMN IF NOT EXISTS)
- New routers are additive (no existing endpoints modified)
- Frontend routes are additive (no existing routes changed)
