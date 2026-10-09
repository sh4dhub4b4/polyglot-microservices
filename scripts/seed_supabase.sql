-- Polyglot Microservices Platform - Schema & Seed Data
-- Paste this entire file into Supabase SQL Editor and run it.

CREATE EXTENSION IF NOT EXISTS ltree;
CREATE EXTENSION IF NOT EXISTS pgcrypto;

CREATE TABLE IF NOT EXISTS pod_catalog (
    id VARCHAR(255) PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    docker_image VARCHAR(255) NOT NULL,
    language VARCHAR(50) NOT NULL,
    is_gui BOOLEAN DEFAULT FALSE,
    base_cost FLOAT DEFAULT 0.0,
    custom_env_id VARCHAR(255),
    owner_faculty_id UUID,
    custom_init_script TEXT
);

CREATE TABLE IF NOT EXISTS tenants (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL,
    type VARCHAR(50) NOT NULL,
    path LTREE NOT NULL UNIQUE,
    compute_credits FLOAT DEFAULT 1000.0,
    subscription_tier VARCHAR(50) DEFAULT 'Basic',
    force_wasm BOOLEAN DEFAULT FALSE
);

CREATE TABLE IF NOT EXISTS users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) NOT NULL UNIQUE,
    display_name VARCHAR(255),
    hashed_password VARCHAR(255),
    role VARCHAR(50) NOT NULL,
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    tenant_path LTREE NOT NULL
);

CREATE TABLE IF NOT EXISTS course_offerings (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    course_catalog_id UUID NOT NULL,
    semester_id UUID NOT NULL,
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    faculty_id UUID NOT NULL REFERENCES users(id),
    section_number VARCHAR(50) NOT NULL,
    max_capacity INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS enrollments (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    student_id UUID NOT NULL REFERENCES users(id),
    course_offering_id UUID NOT NULL REFERENCES course_offerings(id),
    status VARCHAR(50) NOT NULL,
    enrollment_date TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    dropped_date TIMESTAMP WITH TIME ZONE
);

CREATE TABLE IF NOT EXISTS tenant_enabled_pods (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_path LTREE NOT NULL,
    pod_id VARCHAR(255) NOT NULL REFERENCES pod_catalog(id)
);

CREATE TABLE IF NOT EXISTS course_catalog (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    code VARCHAR(20) NOT NULL,
    title VARCHAR(300) NOT NULL,
    description TEXT,
    credits INTEGER NOT NULL DEFAULT 3,
    prerequisites TEXT,
    learning_outcomes TEXT,
    syllabus TEXT,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE
);

CREATE TABLE IF NOT EXISTS semesters (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    name VARCHAR(100) NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS assignments (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    course_offering_id UUID NOT NULL REFERENCES course_offerings(id),
    created_by_faculty_id UUID NOT NULL REFERENCES users(id),
    title VARCHAR(300) NOT NULL,
    description TEXT,
    allowed_pod_id VARCHAR(255) REFERENCES pod_catalog(id),
    max_marks FLOAT DEFAULT 100.0,
    due_date TIMESTAMP WITH TIME ZONE,
    status VARCHAR(50) NOT NULL DEFAULT 'draft',
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE,
    hidden_test_cases TEXT
);

CREATE TABLE IF NOT EXISTS announcements (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    course_offering_id UUID NOT NULL REFERENCES course_offerings(id),
    faculty_id UUID NOT NULL REFERENCES users(id),
    title VARCHAR(300) NOT NULL,
    body TEXT,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS submissions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    assignment_id UUID NOT NULL REFERENCES assignments(id),
    student_id UUID NOT NULL REFERENCES users(id),
    source_code TEXT NOT NULL,
    language VARCHAR(50) NOT NULL,
    status VARCHAR(50) NOT NULL DEFAULT 'submitted',
    submitted_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    stdout TEXT,
    stderr TEXT,
    tests_passed INTEGER DEFAULT 0,
    tests_total INTEGER DEFAULT 0,
    marks_awarded FLOAT,
    grader_feedback TEXT,
    execution_time_ms FLOAT,
    memory_usage_kb FLOAT,
    exit_code INTEGER
);

CREATE TABLE IF NOT EXISTS billing_transactions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    student_id UUID NOT NULL REFERENCES users(id),
    task_id VARCHAR(255) NOT NULL,
    pod_id VARCHAR(255),
    credits_deducted FLOAT NOT NULL,
    execution_time_ms FLOAT,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()
);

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
    CONSTRAINT uq_exam_session_student UNIQUE (exam_id, student_id) 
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

-- Seed Pod Catalog
INSERT INTO pod_catalog (id, name, docker_image, language, is_gui, base_cost) VALUES ('cpp-basic', 'C++ Sandbox', 'eci-cpp-engine:latest', 'cpp', false, 1.0) ON CONFLICT (id) DO NOTHING;
INSERT INTO pod_catalog (id, name, docker_image, language, is_gui, base_cost) VALUES ('python-ds', 'Python Data Science', 'eci-python-engine:latest', 'python', false, 1.5) ON CONFLICT (id) DO NOTHING;
INSERT INTO pod_catalog (id, name, docker_image, language, is_gui, base_cost) VALUES ('java-basic', 'Java 21 JVM', 'eci-jvm-engine:latest', 'jvm', false, 1.2) ON CONFLICT (id) DO NOTHING;
INSERT INTO pod_catalog (id, name, docker_image, language, is_gui, base_cost) VALUES ('csharp-dotnet', 'C# .NET 8.0', 'eci-dotnet-engine:latest', 'dotnet', false, 1.2) ON CONFLICT (id) DO NOTHING;
INSERT INTO pod_catalog (id, name, docker_image, language, is_gui, base_cost) VALUES ('node-js', 'Node.js Engine', 'eci-node-engine:latest', 'javascript', false, 1.0) ON CONFLICT (id) DO NOTHING;
INSERT INTO pod_catalog (id, name, docker_image, language, is_gui, base_cost) VALUES ('go-sys', 'Go 1.22', 'eci-go-engine:latest', 'go', false, 1.0) ON CONFLICT (id) DO NOTHING;
INSERT INTO pod_catalog (id, name, docker_image, language, is_gui, base_cost) VALUES ('rust-sys', 'Rust Cargo', 'eci-rust-engine:latest', 'rust', false, 1.2) ON CONFLICT (id) DO NOTHING;
INSERT INTO pod_catalog (id, name, docker_image, language, is_gui, base_cost) VALUES ('gui-opengl', 'OpenGL GUI', 'eci-gui-engine:latest', 'cpp', true, 3.0) ON CONFLICT (id) DO NOTHING;
INSERT INTO pod_catalog (id, name, docker_image, language, is_gui, base_cost) VALUES ('gui-java', 'Java Swing GUI', 'eci-gui-engine:latest', 'jvm', true, 3.0) ON CONFLICT (id) DO NOTHING;
INSERT INTO pod_catalog (id, name, docker_image, language, is_gui, base_cost) VALUES ('wasm-cpp', 'C++ WASM', 'eci-wasm-engine:latest', 'cpp', false, 1.0) ON CONFLICT (id) DO NOTHING;
INSERT INTO pod_catalog (id, name, docker_image, language, is_gui, base_cost) VALUES ('wasm-rust', 'Rust WASM', 'eci-rust-engine:latest', 'rust', false, 1.0) ON CONFLICT (id) DO NOTHING;
INSERT INTO pod_catalog (id, name, docker_image, language, is_gui, base_cost) VALUES ('wasm-go', 'Go WASM', 'eci-go-engine:latest', 'go', false, 1.0) ON CONFLICT (id) DO NOTHING;

-- Seed Dummy Tenant: University
INSERT INTO tenants (id, name, type, path, compute_credits, subscription_tier) VALUES ('12345678-1234-5678-1234-567812345678', 'University', 'university', 'university', 10000.0, 'Enterprise') ON CONFLICT (id) DO NOTHING;

-- Enable All Pods for Dummy Tenant
INSERT INTO tenant_enabled_pods (id, tenant_path, pod_id) VALUES ('543bea17-84c5-5c81-bf0f-f3ef2f2b93bd', 'university', 'cpp-basic') ON CONFLICT (id) DO NOTHING;
INSERT INTO tenant_enabled_pods (id, tenant_path, pod_id) VALUES ('bf327151-021d-588b-940d-44d4394a2224', 'university', 'python-ds') ON CONFLICT (id) DO NOTHING;
INSERT INTO tenant_enabled_pods (id, tenant_path, pod_id) VALUES ('c078030c-9dd9-5480-b693-4e1cad3e157c', 'university', 'java-basic') ON CONFLICT (id) DO NOTHING;
INSERT INTO tenant_enabled_pods (id, tenant_path, pod_id) VALUES ('5bd3900f-9ecb-5a8c-a6ef-94ba3c05e4d8', 'university', 'csharp-dotnet') ON CONFLICT (id) DO NOTHING;
INSERT INTO tenant_enabled_pods (id, tenant_path, pod_id) VALUES ('4d8ea549-ee19-5a01-b3e0-96d6e18826dd', 'university', 'node-js') ON CONFLICT (id) DO NOTHING;
INSERT INTO tenant_enabled_pods (id, tenant_path, pod_id) VALUES ('ef146e67-b26a-5923-a901-51954ef3742f', 'university', 'go-sys') ON CONFLICT (id) DO NOTHING;
INSERT INTO tenant_enabled_pods (id, tenant_path, pod_id) VALUES ('8520c8ff-dd41-5222-9385-b1335376a9ae', 'university', 'rust-sys') ON CONFLICT (id) DO NOTHING;
INSERT INTO tenant_enabled_pods (id, tenant_path, pod_id) VALUES ('515f70ff-72b5-5dba-b27c-1beb71a52182', 'university', 'gui-opengl') ON CONFLICT (id) DO NOTHING;
INSERT INTO tenant_enabled_pods (id, tenant_path, pod_id) VALUES ('065a5acc-f765-5f66-a951-5e293f6f25e6', 'university', 'gui-java') ON CONFLICT (id) DO NOTHING;
INSERT INTO tenant_enabled_pods (id, tenant_path, pod_id) VALUES ('7d1fd9b4-9eaf-538b-a028-dc22386eb5e6', 'university', 'wasm-cpp') ON CONFLICT (id) DO NOTHING;
INSERT INTO tenant_enabled_pods (id, tenant_path, pod_id) VALUES ('3a106ade-1421-5bc4-95b6-0b6d7304c53d', 'university', 'wasm-rust') ON CONFLICT (id) DO NOTHING;
INSERT INTO tenant_enabled_pods (id, tenant_path, pod_id) VALUES ('7af9292e-1939-52f8-bf80-bb77a508ee36', 'university', 'wasm-go') ON CONFLICT (id) DO NOTHING;
