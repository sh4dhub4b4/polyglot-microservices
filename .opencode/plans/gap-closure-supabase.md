# Gap Closure Plan — Supabase-Native

**Date:** 2026-07-22
**Approach:** All new tables created in Supabase dashboard. All CRUD via `get_client().table()`. Zero Alembic migrations.

---

## Current State

- **12 tables** in Supabase: `tenants`, `users`, `course_catalog`, `semesters`, `course_offerings`, `enrollments`, `assignments`, `submissions`, `announcements`, `pod_catalog`, `billing_transactions`, `tenant_enabled_pods`
- **769 lines** in `academic_router.py` — all CRUD via Supabase client
- **Frontend**: Dashboard, Catalog, Semesters, TeacherCoursePage, StudentCourses, StudentGrades, Gradebook, Admin, Workspace
- **Grader**: 7-language auto-grader working
- **Auth**: JWT + header-based, 3 roles (admin/faculty/student)

## Gap Analysis Summary

| Gap | Priority | Complexity | Defined In |
|-----|----------|------------|------------|
| Exam system (exams, exam_sessions, code_submissions) | CRITICAL | Large | data_dictionary, state_machine_diagram |
| Course modules (hierarchical content with LTREE) | HIGH | Medium | database_schema_erd |
| Enhanced submission metrics (execution_time_ms, memory_kb) | HIGH | Small | data_dictionary |
| Student progress tracker | HIGH | Medium | mvp_scope_matrix |
| Advanced analytics (heatmaps, time-to-completion) | MEDIUM | Medium | mvp_scope_matrix |
| Resources & Files (course file management) | MEDIUM | Medium | architectural_graphs |

---

## Plan: 6 Phases (POLY-006 through POLY-011)

### POLY-006 — Exam System (Supabase tables + backend endpoints)
**Category:** `academic-section`
**Owner:** assessment-engineer
**Complexity:** Large (8-12h)

**Supabase tables to create (via SQL Editor):**
```sql
CREATE TABLE IF NOT EXISTS exams (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    course_offering_id UUID NOT NULL REFERENCES course_offerings(id),
    created_by_faculty_id UUID NOT NULL REFERENCES users(id),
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
```

**Backend endpoints (academic_router.py):**
- `POST /teacher/exams` — create exam
- `GET /teacher/exams` — list my exams
- `PATCH /teacher/exams/{exam_id}` — update exam (title, status, times)
- `DELETE /teacher/exams/{exam_id}` — delete exam
- `POST /teacher/exams/{exam_id}/questions` — add question
- `GET /teacher/exams/{exam_id}/questions` — list questions
- `PATCH /teacher/exams/{exam_id}/questions/{qid}` — update question
- `DELETE /teacher/exams/{exam_id}/questions/{qid}` — delete question
- `GET /teacher/exams/{exam_id}/sessions` — view all sessions
- `GET /student/exams` — list available exams for my courses
- `POST /student/exams/{exam_id}/start` — begin exam session
- `GET /student/exams/{exam_id}/session` — get my session + questions
- `POST /student/exams/{exam_id}/submit` — submit answer for a question
- `POST /student/exams/{exam_id}/finish` — finish exam

**Enums to add to orm_models.py:**
```python
class ExamStatus(enum.Enum):
    DRAFT = "draft"
    PUBLISHED = "published"
    SCHEDULED = "scheduled"
    ACTIVE = "active"
    COMPLETED = "completed"

class ExamSessionStatus(enum.Enum):
    IN_PROGRESS = "in_progress"
    PAUSED = "paused"
    DISCONNECTED = "disconnected"
    SUBMITTED = "submitted"
    TERMINATED = "terminated"
```

**Frontend:**
- `ExamListPage.tsx` — student sees available exams, teacher sees their exams
- `ExamCreatePage.tsx` — teacher creates exam + adds questions
- `ExamTakePage.tsx` — student takes exam (questions, code editor, submit per question)
- `ExamResultsPage.tsx` — teacher sees session results, student sees their scores
- Routes: `/exams`, `/teacher/exams/new`, `/exams/:examId/take`, `/teacher/exams/:examId/results`

---

### POLY-007 — Enhanced Submission Metrics
**Category:** `core-system`
**Owner:** code-execution-engineer
**Complexity:** Small (2-4h)

**Supabase ALTER (via SQL Editor):**
```sql
ALTER TABLE submissions ADD COLUMN IF NOT EXISTS execution_time_ms FLOAT;
ALTER TABLE submissions ADD COLUMN IF NOT EXISTS memory_usage_kb FLOAT;
ALTER TABLE submissions ADD COLUMN IF NOT EXISTS exit_code INTEGER;
```

**Backend changes:**
- Update `student_submit_assignment` to capture and store `execution_time_ms`, `memory_usage_kb`, `exit_code` from grader result
- Update `run_grader` in `grader_service.py` to return these metrics
- Update teacher submission view to expose metrics

**Frontend:**
- Show execution time and memory in submission details (GradebookPage expanded view)

---

### POLY-008 — Course Modules (Hierarchical Content)
**Category:** `academic-section`
**Owner:** api-engineer + ui-engineer
**Complexity:** Medium (6-8h)

**Supabase tables to create:**
```sql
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
```

**Backend endpoints:**
- `GET /teacher/courses/{course_id}/modules` — list module tree
- `POST /teacher/courses/{course_id}/modules` — create module
- `PATCH /teacher/courses/{course_id}/modules/{module_id}` — update module
- `DELETE /teacher/courses/{course_id}/modules/{module_id}` — delete module (cascades children)
- `GET /student/courses/{course_id}/modules` — view module tree (enrolled only)

**Frontend:**
- `CourseModulesPage.tsx` — tree view of modules, teacher can add/edit/reorder
- Add "Modules" tab to TeacherCoursePage
- Add "Modules" link to StudentCourses for enrolled courses

---

### POLY-009 — Student Progress Tracker
**Category:** `academic-section`
**Owner:** analytics-engineer + dashboard-engineer
**Complexity:** Medium (4-6h)

**Backend endpoints (new analytics):**
- `GET /teacher/courses/{course_id}/progress` — per-student completion rates (modules completed, assignments submitted, exam scores)
- `GET /student/progress` — my progress across all courses (modules done, assignments done, overall percentage)
- `GET /teacher/progress/overview` — faculty sees all courses with avg completion rates

**Frontend:**
- `StudentProgressPage.tsx` — student sees their learning path progress
- `FacultyProgressPage.tsx` — faculty sees class-wide progress with per-student breakdown
- Progress bars on Dashboard for enrolled courses

---

### POLY-010 — Advanced Analytics
**Category:** `academic-section`
**Owner:** analytics-engineer
**Complexity:** Medium (4-6h)

**Backend endpoints:**
- `GET /teacher/courses/{course_id}/analytics/submissions` — submission frequency over time
- `GET /teacher/courses/{course_id}/analytics/performance` — per-question difficulty analysis (pass rate, avg time)
- `GET /teacher/courses/{course_id}/analytics/at-risk` — students below threshold (avg < 60%, missing submissions)

**Frontend:**
- Enhance `GradebookPage` with time-series chart (submissions per day)
- Add "At-Risk Students" panel
- Add question difficulty heatmap

---

### POLY-011 — Resources & Files
**Category:** `academic-section`
**Owner:** api-engineer + ui-engineer
**Complexity:** Medium (4-6h)

**Supabase tables to create:**
```sql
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

**Backend endpoints:**
- `GET /teacher/courses/{course_id}/resources` — list resources
- `POST /teacher/courses/{course_id}/resources` — upload resource (Supabase Storage)
- `DELETE /teacher/courses/{course_id}/resources/{resource_id}` — delete resource
- `GET /student/courses/{course_id}/resources` — list resources (enrolled only)

**Frontend:**
- Resources tab on TeacherCoursePage
- Resources list on student course view
- File upload/download UI

---

## Execution Order

| Phase | Task | Depends On | Estimated Time |
|-------|------|------------|---------------|
| 1 | POLY-006: Exam System | — | 8-12h |
| 2 | POLY-007: Enhanced Metrics | — | 2-4h |
| 3 | POLY-008: Course Modules | — | 6-8h |
| 4 | POLY-009: Progress Tracker | POLY-008 | 4-6h |
| 5 | POLY-010: Advanced Analytics | POLY-007 | 4-6h |
| 6 | POLY-011: Resources & Files | — | 4-6h |

**POLY-006, POLY-007, POLY-008, POLY-011 can start in parallel.**
**POLY-009 needs POLY-008 (modules exist to track progress against).**
**POLY-010 needs POLY-007 (enhanced metrics to analyze).**

---

## Supabase Table Creation Workflow

1. Open Supabase dashboard → SQL Editor
2. Paste the CREATE TABLE SQL for the phase
3. Run it
4. Verify table exists in Table Editor
5. Add any RLS policies if needed (optional for MVP)
6. Build backend endpoints using `get_client().table()`
7. Build frontend pages

---

## Files to Touch Per Phase

### POLY-006
- `orm_models.py` — add ExamStatus, ExamSessionStatus enums
- `academic_router.py` — add exam endpoints (~200 lines)
- `api.ts` — add exam API methods
- `App.tsx` — add exam routes
- NEW: `ExamListPage.tsx`, `ExamCreatePage.tsx`, `ExamTakePage.tsx`, `ExamResultsPage.tsx`

### POLY-007
- `grader_service.py` — return execution_time_ms, memory_usage_kb
- `academic_router.py` — update submission endpoint to store metrics
- `GradebookPage.tsx` — show metrics in expanded view

### POLY-008
- `academic_router.py` — add module endpoints (~100 lines)
- `api.ts` — add module API methods
- `App.tsx` — add module routes
- `TeacherCoursePage.tsx` — add Modules tab
- NEW: `CourseModulesPage.tsx`

### POLY-009
- `academic_router.py` — add progress endpoints (~80 lines)
- `api.ts` — add progress API methods
- NEW: `StudentProgressPage.tsx`, `FacultyProgressPage.tsx`
- `Dashboard.tsx` — add progress indicators

### POLY-010
- `academic_router.py` — add advanced analytics endpoints (~60 lines)
- `api.ts` — add analytics API methods
- `GradebookPage.tsx` — add charts

### POLY-011
- `academic_router.py` — add resource endpoints (~60 lines)
- `api.ts` — add resource API methods
- `TeacherCoursePage.tsx` — add Resources tab
- `api.ts` — file upload handling
