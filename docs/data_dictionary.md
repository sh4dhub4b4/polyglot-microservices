# Data Dictionary

This glossary defines the critical entities, business metrics, and database data points utilized in the platform. The PostgreSQL schema is designed for multi-tenancy and scalability.

## 1. Core Entities

### `tenants`
Represents an organization or institution using the platform.
* `id` (UUIDv7): Primary identifier.
* `name` (String): Organization name.
* `tier` (Enum): Subscription tier (e.g., `basic`, `enterprise`).
* `created_at` (Timestamp): Record creation time.

### `users`
Represents an individual accessing the platform.
* `id` (UUIDv7): Primary identifier.
* `tenant_id` (UUIDv7): Foreign key to `tenants.id`.
* `role` (Enum): User role (`system_admin`, `tenant_admin`, `instructor`, `candidate`).
* `email` (String): Unique email address.
* `password_hash` (String): Hashed credentials.
* `is_active` (Boolean): Account status flag.

### `exams`
Represents an assessment session.
* `id` (UUIDv7): Primary identifier.
* `tenant_id` (UUIDv7): Foreign key to `tenants.id`.
* `title` (String): Display name of the exam.
* `status` (Enum): Current state (`draft`, `published`, `scheduled`, `active`, `completed`).
* `start_time` (Timestamp): Scheduled beginning.
* `end_time` (Timestamp): Scheduled conclusion.
* `configuration` (JSONB): Assessment settings (e.g., allowed languages, strict mode).

### `exam_sessions`
Tracks a candidate's specific attempt at an exam.
* `id` (UUIDv7): Primary identifier.
* `exam_id` (UUIDv7): Foreign key to `exams.id`.
* `user_id` (UUIDv7): Foreign key to `users.id`.
* `status` (Enum): Attempt state (`in_progress`, `paused`, `disconnected`, `submitted`, `terminated`).
* `started_at` (Timestamp): Attempt start time.
* `submitted_at` (Timestamp): Attempt completion time.

### `code_submissions`
Records individual code execution requests made by candidates.
* `id` (UUIDv7): Primary identifier.
* `session_id` (UUIDv7): Foreign key to `exam_sessions.id`.
* `question_id` (UUIDv7): Foreign key to the specific question.
* `language` (String): Programming language used (e.g., `python3`, `cpp`, `java`).
* `source_code` (Text): The raw code submitted.
* `execution_time_ms` (Integer): Total execution time inside the sandbox.
* `memory_usage_kb` (Integer): Peak memory usage.
* `status` (Enum): Result state (`pending`, `passed`, `failed`, `timeout`, `memory_limit_exceeded`, `compilation_error`, `runtime_error`).
* `output` (Text): Standard output or error trace (stored for review).

## 2. Business Metrics

* **Code Execution Latency**: The total time from WebSocket request ingestion to the return of the execution result (Target: < 500ms).
* **Sandbox Utilization**: The percentage of active vs. idle execution worker nodes.
* **Submission Pass Rate**: The ratio of `passed` vs total submissions per question, indicating question difficulty.
* **Session Disconnect Rate**: Frequency of transitions to the `disconnected` state during `Active_Exam`.
* **Platform Concurrency**: The total number of active WebSocket connections handled by the API Gateway concurrently.
