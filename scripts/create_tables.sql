-- Run this in Supabase Dashboard > SQL Editor > New Query > Run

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
