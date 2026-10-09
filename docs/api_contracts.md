# API Contracts

## Overview
This document outlines the REST and WebSocket endpoints for the Polyglot Microservices Platform.
The APIs are built using **FastAPI** with async execution and WebSockets for real-time sandbox execution feedback.

## Live Documentation
OpenAPI (Swagger) docs are auto-generated at:
- `http://<host>:8080/docs` — Swagger UI
- `http://<host>:8080/redoc` — ReDoc
- `http://<host>:8080/openapi.json` — OpenAPI JSON schema

## Base URL
All endpoints are prefixed with `/api/v1` (except health and metrics).

## Authentication & Authorization
- **Primary:** `Authorization: Bearer <JWT_TOKEN>` (JWT obtained via `/auth/login` or `/auth/register`)
- **Fallback:** `X-User-ID` and `X-User-Role` headers (for development/testing)
- **Multi-Tenancy:** Tenants are derived from JWT claims; role-based access (Student / Faculty) enforced per endpoint

---

## REST Endpoints

### Auth (`/api/v1/auth`)

#### `POST /auth/login`
Authenticate with email + password.
- **Request Body:**
  ```json
  { "email": "string", "password": "string" }
  ```
- **Response:** `200 OK`
  ```json
  {
    "access_token": "jwt_string",
    "token_type": "bearer",
    "user_id": "uuid",
    "role": "student | faculty | admin",
    "tenant_id": "uuid",
    "display_name": "string"
  }
  ```

#### `POST /auth/register`
Create a new user. Auto-creates a tenant (Starter tier, 500 credits) if no `tenant_id` provided.
- **Request Body:**
  ```json
  {
    "email": "string",
    "password": "string",
    "display_name": "string",
    "role": "student | faculty",
    "tenant_id": "uuid (optional)"
  }
  ```
- **Response:** `201 Created` — Same shape as login response (returns JWT)

---

### Academic Teacher (`/api/v1/academic/teacher`)

#### `GET /teacher/courses`
List course offerings taught by the authenticated faculty.
- **Auth:** Faculty only
- **Response:** `200 OK`
  ```json
  [{
    "id": "uuid",
    "section_number": "string",
    "max_capacity": 40,
    "tenant_id": "uuid"
  }]
  ```

#### `POST /teacher/courses`
Create a new course offering.
- **Auth:** Faculty only
- **Request Body:**
  ```json
  { "section_number": "CS101-A", "max_capacity": 40 }
  ```
- **Response:** `201 Created`
  ```json
  { "id": "uuid", "section_number": "string", "status": "created" }
  ```

#### `POST /teacher/assignments`
Create and publish an assignment with hidden test cases (auto-graded).
- **Auth:** Faculty only
- **Request Body:**
  ```json
  {
    "course_offering_id": "uuid",
    "title": "Linked List Implementation",
    "description": "Implement a doubly linked list...",
    "allowed_pod_id": "cpp-basic",
    "max_marks": 100,
    "due_date": "2026-07-01T23:59:00Z",
    "hidden_test_cases": [{"stdin": "5", "expected_stdout": "10"}]
  }
  ```
- **Response:** `201 Created`
  ```json
  { "id": "uuid", "title": "string", "status": "published" }
  ```

#### `GET /teacher/assignments/{assignment_id}/submissions`
View all student submissions for an assignment.
- **Auth:** Faculty (must own the assignment)
- **Response:** `200 OK`
  ```json
  [{
    "submission_id": "uuid",
    "student_id": "uuid",
    "language": "string",
    "status": "submitted | graded | resubmitted",
    "submitted_at": "iso_timestamp",
    "tests_passed": 0,
    "tests_total": 0,
    "marks_awarded": 0.0,
    "feedback": "string"
  }]
  ```

#### `PATCH /teacher/submissions/{submission_id}/grade`
Manually override grade and feedback for a student submission.
- **Auth:** Faculty
- **Request Body:**
  ```json
  { "marks_awarded": 85.0, "feedback": "Great work!" }
  ```
- **Response:** `200 OK`
  ```json
  { "status": "graded", "marks_awarded": 85.0 }
  ```

---

### Academic Student (`/api/v1/academic/student`)

#### `GET /student/courses`
List course offerings the student is actively enrolled in.
- **Auth:** Student only
- **Response:** `200 OK`
  ```json
  [{
    "enrollment_id": "uuid",
    "course_offering_id": "uuid",
    "section_number": "string",
    "faculty_id": "uuid"
  }]
  ```

#### `GET /student/courses/{course_offering_id}/assignments`
View published assignments for an enrolled course.
- **Auth:** Student (must be enrolled)
- **Response:** `200 OK`
  ```json
  [{
    "id": "uuid",
    "title": "string",
    "description": "string",
    "allowed_pod_id": "string",
    "max_marks": 100.0,
    "due_date": "iso_timestamp"
  }]
  ```

#### `POST /student/assignments/{assignment_id}/submit`
Submit code for an assignment. Auto-graded against hidden test cases.
- **Auth:** Student
- **Request Body:**
  ```json
  { "source_code": "int main(){...}", "language": "cpp-basic" }
  ```
- **Response:** `201 Created`
  ```json
  {
    "submission_id": "uuid",
    "status": "graded | submitted",
    "tests_passed": 3,
    "tests_total": 5,
    "marks_awarded": 60.0,
    "message": "Submitted successfully! 3/5 test cases passed.",
    "feedback": ["Test 1: PASS", "Test 2: FAIL"]
  }
  ```

#### `GET /student/my-submissions`
View all submissions made by the authenticated student, across all courses.
- **Auth:** Student
- **Response:** `200 OK`
  ```json
  [{
    "submission_id": "uuid",
    "assignment_id": "uuid",
    "language": "string",
    "status": "string",
    "submitted_at": "iso_timestamp",
    "marks_awarded": 0.0,
    "tests_passed": 0,
    "tests_total": 0
  }]
  ```

---

### Billing (`/api/v1/academic/billing`)

#### `GET /billing/credits`
View compute credit balance and recent transactions for the tenant.
- **Auth:** Faculty or Student
- **Response:** `200 OK`
  ```json
  {
    "tenant_name": "string",
    "subscription_tier": "Starter | Pro | Enterprise",
    "compute_credits_remaining": 500.0,
    "recent_transactions": [{
      "task_id": "string",
      "student_id": "uuid",
      "pod_id": "string",
      "credits_deducted": 0.05,
      "execution_time_ms": 42.0,
      "created_at": "iso_timestamp"
    }]
  }
  ```

---

### Enrollments (`/api/v1/enrollments`)

#### `POST /enrollments/`
Enroll a student in a course offering.
- **Request Body:**
  ```json
  { "student_id": "uuid", "course_offering_id": "uuid" }
  ```
- **Response:** `201 Created`
  ```json
  {
    "id": "uuid",
    "student_id": "uuid",
    "course_offering_id": "uuid",
    "status": "active | dropped",
    "enrollment_date": "iso_timestamp"
  }
  ```

---

### Teacher Dashboard (`/api/v1/teacher`)

#### `GET /teacher/courses/{faculty_id}`
List courses for a specific faculty member by ID.
- **Response:** `200 OK`
  ```json
  [{
    "id": "uuid",
    "section_number": "string",
    "max_capacity": 40
  }]
  ```

#### `POST /teacher/env/customize`
Create a custom sandbox environment by extending a base pod image. Allows injecting init scripts and custom compute limits.
- **Request Body:**
  ```json
  {
    "faculty_id": "uuid",
    "base_image": "cpp-basic",
    "custom_env_id": "custom_cpp_101",
    "custom_init_script": "apt-get install gdb",
    "base_cost": 1.5
  }
  ```
- **Response:** `201 Created`
  ```json
  {
    "id": "uuid",
    "name": "string",
    "docker_image": "string",
    "custom_env_id": "string",
    "custom_init_script": "string"
  }
  ```

---

### Health & Observability

#### `GET /`
Redirects to the static login page.
- **Response:** `302 Redirect` → `/static/login.html`

#### `GET /api/health`
Service health check (no auth required).
- **Response:** `200 OK`
  ```json
  { "status": "Gateway is alive" }
  ```

#### `GET /metrics`
Prometheus metrics endpoint (OpenMetrics format).
- **Response:** `200 OK` — `text/plain` — Prometheus metrics

---

## WebSocket Endpoints

### Sandbox Code Execution

#### `WS /ws/execute`
Establishes a bi-directional real-time connection for code execution. Interfaces with the C++/WASM Sandbox engine for safe execution.

**Connection:**
Connect directly to `ws://<host>:8080/ws/execute`. No initial query params needed — authentication is handled in-message.

**Client to Server Messages:**
```json
{
  "course_module_id": "uuidv7",
  "language": "cpp-basic",
  "source_code": "#include <iostream>\nint main() { std::cout << \"Hello\"; return 0; }",
  "stdin_data": "optional stdin string",
  "student_id": "uuid",
  "course_code": "CS101",
  "mode": "batch | interactive"
}
```

**`mode` field:**
- `batch` (default): One-way execution — submit code, receive result when done
- `interactive`: Real-time bidirectional — stdout/stderr streamed live, user can send stdin mid-execution

**Server to Client Messages (Batch Mode):**
```json
// 1. Queued
{ "status": "queued", "message": "Request queued securely..." }

// 2. Provisioning
{ "status": "provisioning", "message": "Allocating secure K8s cluster resources..." }

// 3. Executing
{ "status": "executing", "message": "Sandbox [pod-name] is ready!", "pod_name": "..." }

// 4. Completed
{ "status": "completed", "message": "Execution finished successfully", "stdout": "...", "stderr": "...", "exit_code": 0, "execution_time_ms": 42 }

// 5. Error
{ "status": "error", "message": "Orchestrator error: ...", "postmortem_data": {...} }
```

**Server to Client Messages (Interactive Mode):**
```json
// Status updates (same as batch)
{ "status": "queued"|"provisioning"|"executing"|"completed"|"error", ... }

// Real-time stdout/stderr streaming
{ "status": "running", "stream": "stdout", "chunk": "Hello World\n" }

// Completed with results
{ "status": "completed", "exit_code": 0, "execution_time_ms": 42 }
```

**Client to Server Messages (Interactive Mode only):**
```json
// Send stdin during execution
{ "stdin_data": "user input\n" }

// Close stdin stream (EOF)
{ "close_stdin": true }
```

---

## Execution Architecture

```
Frontend ←WS→ API Gateway ←Redis PubSub→ Worker ←HTTP/WS→ C++/Python Engine Pod
```

### Modes
| Mode | Transport | Use Case |
|------|-----------|----------|
| **Batch** | HTTP POST to engine pod | Auto-graded assignments, simple execution |
| **Interactive** | WebSocket relay via Redis PubSub | Real-time coding, stdin/stdout streaming |

### Lightweight Execution (WASM Offloading)
Simple standard-library-only payloads are automatically detected (`use_cases/wasm_router.py`) and executed **locally** in the API Gateway process, bypassing K8s entirely. This saves cloud execution costs.

### Credit Billing
Execution deducts compute credits from the student's tenant:
```
credits_deducted = max(0.01, (execution_time_ms / 1000) * pod_base_cost)
```
