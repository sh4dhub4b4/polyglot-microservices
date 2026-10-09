"""Generate seed_supabase.sql — standalone, no project imports needed."""
import uuid

tables = {
    "pod_catalog": [
        ("id", "VARCHAR(255) PRIMARY KEY"),
        ("name", "VARCHAR(255) NOT NULL"),
        ("docker_image", "VARCHAR(255) NOT NULL"),
        ("language", "VARCHAR(50) NOT NULL"),
        ("is_gui", "BOOLEAN DEFAULT FALSE"),
        ("base_cost", "FLOAT DEFAULT 0.0"),
        ("custom_env_id", "VARCHAR(255)"),
        ("owner_faculty_id", "UUID"),
        ("custom_init_script", "TEXT"),
    ],
    "tenants": [
        ("id", "UUID PRIMARY KEY DEFAULT gen_random_uuid()"),
        ("name", "VARCHAR(255) NOT NULL"),
        ("type", "VARCHAR(50) NOT NULL"),
        ("path", "LTREE NOT NULL UNIQUE"),
        ("compute_credits", "FLOAT DEFAULT 1000.0"),
        ("subscription_tier", "VARCHAR(50) DEFAULT 'Basic'"),
        ("force_wasm", "BOOLEAN DEFAULT FALSE"),
    ],
    "users": [
        ("id", "UUID PRIMARY KEY DEFAULT gen_random_uuid()"),
        ("email", "VARCHAR(255) NOT NULL UNIQUE"),
        ("display_name", "VARCHAR(255)"),
        ("hashed_password", "VARCHAR(255)"),
        ("role", "VARCHAR(50) NOT NULL"),
        ("tenant_id", "UUID NOT NULL REFERENCES tenants(id)"),
        ("tenant_path", "LTREE NOT NULL"),
    ],
    "course_offerings": [
        ("id", "UUID PRIMARY KEY DEFAULT gen_random_uuid()"),
        ("course_catalog_id", "UUID NOT NULL"),
        ("semester_id", "UUID NOT NULL"),
        ("tenant_id", "UUID NOT NULL REFERENCES tenants(id)"),
        ("faculty_id", "UUID NOT NULL REFERENCES users(id)"),
        ("section_number", "VARCHAR(50) NOT NULL"),
        ("max_capacity", "INTEGER NOT NULL"),
    ],
    "enrollments": [
        ("id", "UUID PRIMARY KEY DEFAULT gen_random_uuid()"),
        ("student_id", "UUID NOT NULL REFERENCES users(id)"),
        ("course_offering_id", "UUID NOT NULL REFERENCES course_offerings(id)"),
        ("status", "VARCHAR(50) NOT NULL"),
        ("enrollment_date", "TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()"),
        ("dropped_date", "TIMESTAMP WITH TIME ZONE"),
    ],
    "tenant_enabled_pods": [
        ("id", "UUID PRIMARY KEY DEFAULT gen_random_uuid()"),
        ("tenant_path", "LTREE NOT NULL"),
        ("pod_id", "VARCHAR(255) NOT NULL REFERENCES pod_catalog(id)"),
    ],
    "course_catalog": [
        ("id", "UUID PRIMARY KEY DEFAULT gen_random_uuid()"),
        ("tenant_id", "UUID NOT NULL REFERENCES tenants(id)"),
        ("code", "VARCHAR(20) NOT NULL"),
        ("title", "VARCHAR(300) NOT NULL"),
        ("description", "TEXT"),
        ("credits", "INTEGER NOT NULL DEFAULT 3"),
        ("prerequisites", "TEXT"),
        ("learning_outcomes", "TEXT"),
        ("syllabus", "TEXT"),
        ("created_at", "TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()"),
        ("updated_at", "TIMESTAMP WITH TIME ZONE"),
    ],
    "semesters": [
        ("id", "UUID PRIMARY KEY DEFAULT gen_random_uuid()"),
        ("tenant_id", "UUID NOT NULL REFERENCES tenants(id)"),
        ("name", "VARCHAR(100) NOT NULL"),
        ("start_date", "DATE NOT NULL"),
        ("end_date", "DATE NOT NULL"),
        ("created_at", "TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()"),
    ],
    "assignments": [
        ("id", "UUID PRIMARY KEY DEFAULT gen_random_uuid()"),
        ("course_offering_id", "UUID NOT NULL REFERENCES course_offerings(id)"),
        ("created_by_faculty_id", "UUID NOT NULL REFERENCES users(id)"),
        ("title", "VARCHAR(300) NOT NULL"),
        ("description", "TEXT"),
        ("allowed_pod_id", "VARCHAR(255) REFERENCES pod_catalog(id)"),
        ("max_marks", "FLOAT DEFAULT 100.0"),
        ("due_date", "TIMESTAMP WITH TIME ZONE"),
        ("status", "VARCHAR(50) NOT NULL DEFAULT 'draft'"),
        ("created_at", "TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()"),
        ("updated_at", "TIMESTAMP WITH TIME ZONE"),
        ("hidden_test_cases", "TEXT"),
    ],
    "announcements": [
        ("id", "UUID PRIMARY KEY DEFAULT gen_random_uuid()"),
        ("course_offering_id", "UUID NOT NULL REFERENCES course_offerings(id)"),
        ("faculty_id", "UUID NOT NULL REFERENCES users(id)"),
        ("title", "VARCHAR(300) NOT NULL"),
        ("body", "TEXT"),
        ("created_at", "TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()"),
    ],
    "submissions": [
        ("id", "UUID PRIMARY KEY DEFAULT gen_random_uuid()"),
        ("assignment_id", "UUID NOT NULL REFERENCES assignments(id)"),
        ("student_id", "UUID NOT NULL REFERENCES users(id)"),
        ("source_code", "TEXT NOT NULL"),
        ("language", "VARCHAR(50) NOT NULL"),
        ("status", "VARCHAR(50) NOT NULL DEFAULT 'submitted'"),
        ("submitted_at", "TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()"),
        ("stdout", "TEXT"),
        ("stderr", "TEXT"),
        ("tests_passed", "INTEGER DEFAULT 0"),
        ("tests_total", "INTEGER DEFAULT 0"),
        ("marks_awarded", "FLOAT"),
        ("grader_feedback", "TEXT"),
        ("execution_time_ms", "FLOAT"),
        ("memory_usage_kb", "FLOAT"),
        ("exit_code", "INTEGER"),
    ],
    "billing_transactions": [
        ("id", "UUID PRIMARY KEY DEFAULT gen_random_uuid()"),
        ("tenant_id", "UUID NOT NULL REFERENCES tenants(id)"),
        ("student_id", "UUID NOT NULL REFERENCES users(id)"),
        ("task_id", "VARCHAR(255) NOT NULL"),
        ("pod_id", "VARCHAR(255)"),
        ("credits_deducted", "FLOAT NOT NULL"),
        ("execution_time_ms", "FLOAT"),
        ("created_at", "TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()"),
    ],
    "exams": [
        ("id", "UUID PRIMARY KEY DEFAULT gen_random_uuid()"),
        ("tenant_id", "UUID NOT NULL REFERENCES tenants(id)"),
        ("course_offering_id", "UUID NOT NULL REFERENCES course_offerings(id)"),
        ("faculty_id", "UUID NOT NULL REFERENCES users(id)"),
        ("title", "VARCHAR(300) NOT NULL"),
        ("description", "TEXT"),
        ("status", "VARCHAR(50) NOT NULL DEFAULT 'draft'"),
        ("start_time", "TIMESTAMPTZ"),
        ("end_time", "TIMESTAMPTZ"),
        ("configuration", "JSONB DEFAULT '{}'"),
        ("max_attempts", "INTEGER DEFAULT 1"),
        ("shuffle_questions", "BOOLEAN DEFAULT FALSE"),
        ("created_at", "TIMESTAMPTZ NOT NULL DEFAULT NOW()"),
        ("updated_at", "TIMESTAMPTZ"),
    ],
    "exam_questions": [
        ("id", "UUID PRIMARY KEY DEFAULT gen_random_uuid()"),
        ("exam_id", "UUID NOT NULL REFERENCES exams(id) ON DELETE CASCADE"),
        ("title", "VARCHAR(300) NOT NULL"),
        ("description", "TEXT"),
        ("language", "VARCHAR(50) NOT NULL DEFAULT 'cpp-basic'"),
        ("max_marks", "FLOAT DEFAULT 100.0"),
        ("sort_order", "INTEGER DEFAULT 0"),
        ("hidden_test_cases", "TEXT"),
        ("starter_code", "TEXT"),
        ("created_at", "TIMESTAMPTZ NOT NULL DEFAULT NOW()"),
    ],
    "exam_sessions": [
        ("id", "UUID PRIMARY KEY DEFAULT gen_random_uuid()"),
        ("exam_id", "UUID NOT NULL REFERENCES exams(id)"),
        ("student_id", "UUID NOT NULL REFERENCES users(id)"),
        ("status", "VARCHAR(50) NOT NULL DEFAULT 'in_progress'"),
        ("started_at", "TIMESTAMPTZ NOT NULL DEFAULT NOW()"),
        ("submitted_at", "TIMESTAMPTZ"),
        ("paused_at", "TIMESTAMPTZ"),
        ("total_marks", "FLOAT DEFAULT 0"),
        ("CONSTRAINT uq_exam_session_student UNIQUE (exam_id, student_id)", ""),
    ],
    "exam_submissions": [
        ("id", "UUID PRIMARY KEY DEFAULT gen_random_uuid()"),
        ("session_id", "UUID NOT NULL REFERENCES exam_sessions(id) ON DELETE CASCADE"),
        ("question_id", "UUID NOT NULL REFERENCES exam_questions(id)"),
        ("student_id", "UUID NOT NULL REFERENCES users(id)"),
        ("source_code", "TEXT NOT NULL"),
        ("language", "VARCHAR(50) NOT NULL"),
        ("status", "VARCHAR(50) NOT NULL DEFAULT 'pending'"),
        ("tests_passed", "INTEGER DEFAULT 0"),
        ("tests_total", "INTEGER DEFAULT 0"),
        ("marks_awarded", "FLOAT DEFAULT 0"),
        ("execution_time_ms", "FLOAT"),
        ("memory_usage_kb", "FLOAT"),
        ("stdout", "TEXT"),
        ("stderr", "TEXT"),
        ("grader_feedback", "TEXT"),
        ("submitted_at", "TIMESTAMPTZ NOT NULL DEFAULT NOW()"),
    ],
    "course_modules": [
        ("id", "UUID PRIMARY KEY DEFAULT gen_random_uuid()"),
        ("course_offering_id", "UUID NOT NULL REFERENCES course_offerings(id) ON DELETE CASCADE"),
        ("parent_id", "UUID REFERENCES course_modules(id) ON DELETE CASCADE"),
        ("title", "VARCHAR(300) NOT NULL"),
        ("description", "TEXT"),
        ("content_type", "VARCHAR(50) NOT NULL DEFAULT 'lesson'"),
        ("sort_order", "INTEGER DEFAULT 0"),
        ("content", "JSONB DEFAULT '{}'"),
        ("created_at", "TIMESTAMPTZ NOT NULL DEFAULT NOW()"),
        ("updated_at", "TIMESTAMPTZ"),
    ],
    "course_resources": [
        ("id", "UUID PRIMARY KEY DEFAULT gen_random_uuid()"),
        ("course_offering_id", "UUID NOT NULL REFERENCES course_offerings(id) ON DELETE CASCADE"),
        ("uploaded_by", "UUID NOT NULL REFERENCES users(id)"),
        ("title", "VARCHAR(300) NOT NULL"),
        ("file_type", "VARCHAR(50) NOT NULL"),
        ("file_url", "TEXT NOT NULL"),
        ("file_size_bytes", "BIGINT"),
        ("created_at", "TIMESTAMPTZ NOT NULL DEFAULT NOW()"),
    ],
}

lines = [
    "-- Polyglot Microservices Platform - Schema & Seed Data",
    "-- Paste this entire file into Supabase SQL Editor and run it.",
    "",
    "CREATE EXTENSION IF NOT EXISTS ltree;",
    "CREATE EXTENSION IF NOT EXISTS pgcrypto;",
    "",
]

# Create tables — ordered by dependency
table_order = ["pod_catalog", "tenants", "users", "course_offerings", "enrollments",
               "tenant_enabled_pods", "course_catalog", "semesters", "assignments",
               "announcements", "submissions", "billing_transactions",
               "exams", "exam_questions", "exam_sessions", "exam_submissions",
               "course_modules", "course_resources"]

for name in table_order:
    cols = tables[name]
    lines.append(f"CREATE TABLE IF NOT EXISTS {name} (")
    col_defs = [f"    {c[0]} {c[1]}" for c in cols]
    lines.append(",\n".join(col_defs))
    lines.append(");")
    lines.append("")

# Seed data
pods = [
    ('cpp-basic', 'C++ Sandbox', 'eci-cpp-engine:latest', 'cpp', False, 1.0),
    ('python-ds', 'Python Data Science', 'eci-python-engine:latest', 'python', False, 1.5),
    ('java-basic', 'Java 21 JVM', 'eci-jvm-engine:latest', 'jvm', False, 1.2),
    ('csharp-dotnet', 'C# .NET 8.0', 'eci-dotnet-engine:latest', 'dotnet', False, 1.2),
    ('node-js', 'Node.js Engine', 'eci-node-engine:latest', 'javascript', False, 1.0),
    ('go-sys', 'Go 1.22', 'eci-go-engine:latest', 'go', False, 1.0),
    ('rust-sys', 'Rust Cargo', 'eci-rust-engine:latest', 'rust', False, 1.2),
    ('gui-opengl', 'OpenGL GUI', 'eci-gui-engine:latest', 'cpp', True, 3.0),
    ('gui-java', 'Java Swing GUI', 'eci-gui-engine:latest', 'jvm', True, 3.0),
    ('wasm-cpp', 'C++ WASM', 'eci-wasm-engine:latest', 'cpp', False, 1.0),
    ('wasm-rust', 'Rust WASM', 'eci-rust-engine:latest', 'rust', False, 1.0),
    ('wasm-go', 'Go WASM', 'eci-go-engine:latest', 'go', False, 1.0),
]

lines.append("-- Seed Pod Catalog")
for p in pods:
    lines.append(
        f"INSERT INTO pod_catalog (id, name, docker_image, language, is_gui, base_cost) "
        f"VALUES ('{p[0]}', '{p[1]}', '{p[2]}', '{p[3]}', {str(p[4]).lower()}, {p[5]}) "
        f"ON CONFLICT (id) DO NOTHING;"
    )
lines.append("")

import datetime
tenant_id = "12345678-1234-5678-1234-567812345678"
lines.append(f"-- Seed Dummy Tenant: University")
lines.append(
    f"INSERT INTO tenants (id, name, type, path, compute_credits, subscription_tier) "
    f"VALUES ('{tenant_id}', 'University', 'university', 'university', 10000.0, 'Enterprise') "
    f"ON CONFLICT (id) DO NOTHING;"
)
lines.append("")

lines.append("-- Enable All Pods for Dummy Tenant")
for p in pods:
    uid = str(uuid.uuid5(uuid.NAMESPACE_DNS, f"university-{p[0]}"))
    lines.append(
        f"INSERT INTO tenant_enabled_pods (id, tenant_path, pod_id) "
        f"VALUES ('{uid}', 'university', '{p[0]}') "
        f"ON CONFLICT (id) DO NOTHING;"
    )
lines.append("")

sql = "\n".join(lines)
out = __file__.replace("gen_sql.py", "seed_supabase.sql")
with open(out, "w") as f:
    f.write(sql)
print(f"Written {out} ({len(lines)} lines)")
