# Database Schema & ERD

## Overview
The database uses PostgreSQL to handle Multi-Tenancy, Users, Courses, and Submissions.
We utilize **UUIDv7** for primary keys to ensure time-ordered, sortable unique identifiers across all tables.
Hierarchical structures (e.g., Tenant hierarchies or Course structures) utilize PostgreSQL's **LTree** extension.

## Entity-Relationship Diagram
```mermaid
erDiagram
    TENANT ||--o{ USER : contains
    TENANT ||--o{ COURSE : owns
    USER ||--o{ SUBMISSION : creates
    COURSE ||--o{ COURSE_MODULE : contains
    COURSE_MODULE ||--o{ SUBMISSION : requires

    TENANT {
        uuidv7 id PK
        string name
        ltree path "Hierarchical path for sub-tenants"
        timestamp created_at
        timestamp updated_at
    }

    USER {
        uuidv7 id PK
        uuidv7 tenant_id FK
        string email
        string password_hash
        string role
        timestamp created_at
        timestamp updated_at
    }

    COURSE {
        uuidv7 id PK
        uuidv7 tenant_id FK
        string title
        text description
        timestamp created_at
        timestamp updated_at
    }

    COURSE_MODULE {
        uuidv7 id PK
        uuidv7 course_id FK
        ltree module_path "Hierarchical structure of course content"
        string title
        text content
    }

    SUBMISSION {
        uuidv7 id PK
        uuidv7 user_id FK
        uuidv7 course_module_id FK
        string language
        text code
        string status "PENDING, RUNNING, COMPLETED, FAILED"
        jsonb result "Execution output and metrics"
        timestamp created_at
        timestamp updated_at
    }
```

## Tables Details

### `tenants`
- `id` (UUIDv7, PK)
- `name` (VARCHAR)
- `path` (LTREE): Used to manage parent-child tenant organizations.
- `created_at` (TIMESTAMPTZ)
- `updated_at` (TIMESTAMPTZ)

### `users`
- `id` (UUIDv7, PK)
- `tenant_id` (UUIDv7, FK to tenants)
- `email` (VARCHAR, Unique per tenant)
- `password_hash` (VARCHAR)
- `role` (VARCHAR): e.g., ADMIN, INSTRUCTOR, STUDENT
- `created_at` (TIMESTAMPTZ)
- `updated_at` (TIMESTAMPTZ)

### `courses`
- `id` (UUIDv7, PK)
- `tenant_id` (UUIDv7, FK to tenants)
- `title` (VARCHAR)
- `description` (TEXT)
- `created_at` (TIMESTAMPTZ)
- `updated_at` (TIMESTAMPTZ)

### `course_modules`
- `id` (UUIDv7, PK)
- `course_id` (UUIDv7, FK to courses)
- `module_path` (LTREE): e.g., `chapter1.lesson1.exercise1`
- `title` (VARCHAR)
- `content` (TEXT)

### `submissions`
- `id` (UUIDv7, PK)
- `user_id` (UUIDv7, FK to users)
- `course_module_id` (UUIDv7, FK to course_modules)
- `language` (VARCHAR)
- `code` (TEXT)
- `status` (VARCHAR)
- `result` (JSONB): Contains sandbox execution results (stdout, stderr, exit code, execution time).
- `created_at` (TIMESTAMPTZ)
- `updated_at` (TIMESTAMPTZ)

## Indexes
- B-Tree index on `tenants.id`, `users.id`, `courses.id`, `course_modules.id`, `submissions.id`.
- GiST index on `tenants.path` and `course_modules.module_path` for efficient hierarchical queries.
- B-Tree index on `users.tenant_id`, `courses.tenant_id`, `submissions.user_id` for join performance.
- GIN index on `submissions.result` for querying specific JSON attributes.

## Multi-Tenancy Strategy
Row-Level Security (RLS) is applied to all tenant-scoped tables (`users`, `courses`, `submissions`). 
The current tenant context is set via session variables during database transactions, ensuring data isolation at the database level.
