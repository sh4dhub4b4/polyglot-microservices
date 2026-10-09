# 🏆 Polyglot Sandbox Architecture Achievements

## 🚀 Architecture Realignment Complete: Stale Pod Defense (May 2026)

We have successfully overhauled the Kubernetes Sandbox configurations to establish an ultra-reliable, self-healing execution environment. The `eci-sandboxes` namespace is now highly symmetrical and protected against zombie pods.

### ⚖️ 1. Engine Normalization (Exactly 3 Replicas)
All language engines are now equally scaled to 3 instances to ensure consistent Zero Cold-Start latency across the board:

* **Native Engine (C, C++, Rust, Go):** 3 Replicas (`prewarmed-cpp-engine`)
* **Scripting Engine (Python, Node.js):** 3 Replicas (`prewarmed-python-engine`)
* **JVM Engine (Java, Kotlin):** 3 Replicas (`prewarmed-jvm-engine`)
* **.NET Engine (C#):** 3 Replicas (`prewarmed-dotnet-engine`)

This drops the total pre-warmed pod count from 14 to **12**, saving critical server memory while maintaining high availability.

### 🧟 2. Stale Pod Mitigation (Liveness Probes)
We have successfully implemented **TCP Socket Liveness Probes** inside both the static Kubernetes manifests (`08-prewarmed-engines.yaml`) and the dynamic Python provisioner (`k8s_manager.py`).

```yaml
          livenessProbe:
            tcpSocket:
              port: 8080
            initialDelaySeconds: 5
            periodSeconds: 10
            timeoutSeconds: 3
            failureThreshold: 3
```

**How it works:**
1. Kubernetes pings port `8080` inside every sandbox container every 10 seconds.
2. If a student's code manages to completely freeze the C++ Sandbox Orchestrator (e.g., an infinite loop that bypasses the internal `waitpid` timeout), the port stops responding.
3. After 3 consecutive failed pings (30 seconds), Kubernetes acts as a ruthless doctor—it kills the frozen container and automatically deploys a fresh one.

### ✅ Cluster Verification Status
The entire infrastructure has been rebuilt (`make all-local`), and Kubernetes has successfully rolled out the new orchestrator and all 12 sandbox pods. The system is now fully self-healing and impervious to Resource Starvation!

---

## 🎓 Academic Layer: Auto-Grader & Assignment System (June 2026)

Built a complete Google Classroom-equivalent academic layer with real code grading.

### 📝 Assignment Engine
- **Assignment CRUD** — Teachers create assignments with title, description, max marks, due date, allowed pod type
- **Hidden Test Cases** — Each assignment stores JSON test cases (`[{"stdin": "5", "expected_stdout": "10"}]`) as a secret spec
- **Status Lifecycle** — Assignments flow through `DRAFT → PUBLISHED → CLOSED`; only published assignments are visible to students

### 🤖 Real Auto-Grader (`src/use_cases/grader_service.py`)
- Replaced the **mock grader** (always 100%) with a **real subprocess-based grader**
- Compiles C++ via `g++ -std=c++17 -O2` and runs Python via `python` inside isolated temp directories
- Runs each test case independently with 10s timeout per case
- Returns per-test `PASS/FAIL/TIMEOUT/SKIP` feedback, marks proportionally awarded (`passed/total * max_marks`)
- Supports graceful degradation: missing compiler → graceful skip, not server crash
- **6 unit tests** covering: all-pass, some-fail, no tests, empty source, compile errors, timeout

### 📬 Submission System
- Students submit code with language selection; auto-grader runs immediately
- Resubmissions update existing record (status: `RESUBMITTED`), preserving history
- Stores stdout, stderr, tests_passed, tests_total, marks_awarded, grader_feedback
- Teacher dashboard: view all submissions per assignment, manually override grades

### 🧪 Teacher Endpoints
- `GET /api/v1/academic/teacher/courses` — list my courses
- `POST /api/v1/academic/teacher/courses` — create a course offering
- `POST /api/v1/academic/teacher/assignments` — publish an assignment with hidden tests
- `GET /api/v1/academic/teacher/assignments/{id}/submissions` — view all student submissions
- `PATCH /api/v1/academic/teacher/submissions/{id}/grade` — manual grade override

### 🧑‍🎓 Student Endpoints
- `GET /api/v1/academic/student/courses` — list enrolled courses
- `GET /api/v1/academic/student/courses/{id}/assignments` — view assignments
- `POST /api/v1/academic/student/assignments/{id}/submit` — submit code (auto-graded)
- `GET /api/v1/academic/student/my-submissions` — view personal submission history

---

## 🔐 JWT Authentication & Multi-Tenant User System (June 2026)

Replaced the insecure plaintext `X-User-ID` headers with proper token-based authentication.

### 🔑 Auth Service (`src/use_cases/auth_service.py`)
- **HS256 JWT tokens** with `sub` (user_id), `role`, `tenant_id` claims, 8-hour expiry by default
- **bcrypt password hashing** — industry-standard, no `passlib` dependency (Python 3.14 compatible)
- `create_access_token()` / `decode_access_token()` — simple API, returns `None` on invalid tokens (never throws)

### 🔐 Auth Router (`src/presentation/auth_router.py`)
- `POST /api/v1/auth/register` — sign up with email + password + display_name; auto-creates a tenant (Starter tier, 500 compute credits)
- `POST /api/v1/auth/login` — verify credentials, return JWT + user_id + role + tenant_id + display_name
- Auto-tenant creation with `TenantType.UNIVERSITY`, LTree path, unique constraint

### 🛡️ Academic Router Auth Integration
- `get_current_user` dependency — validates Bearer token via `HTTPBearer`, falls back to legacy `X-User-ID`/`X-User-Role` headers for backward compatibility
- `require_faculty` / `require_student` — role-based access control decorators
- **3 unit tests** covering: hash/verify cycle, create/decode token, invalid token rejection

### 🌐 Frontend Login
- `static/login.html` — email/password login form, registration mode toggle, demo presets with auto-registration
- `static/api.js` — JWT-based `login(email, password)`, `register()`, Bearer token in all API request headers

---

## 💻 Local Execution Engine (June 2026)

Replaced the fake WASM execution (`"Executed X bytes"`) with real subprocess-based local execution.

### Local Executor (`src/use_cases/local_executor.py`)
- `execute_cpp()` — writes source to temp file, compiles with `g++ -std=c++17 -O2`, runs binary, returns stdout/stderr/exit_code/execution_time_ms
- `execute_python()` — writes source to temp file, runs via `python`, same return structure
- `execute_local()` — dispatcher that routes C++ vs Python; returns error for unsupported languages
- **Windows handle inheritance fix** — uses `STARTUPINFO` + `CREATE_NO_WINDOW` to prevent `[WinError 6]` under pytest

### WebSocket Execution Path
- `execution_ws.py` now detects lightweight payloads via `is_lightweight_payload()` and executes locally — bypassing K8s pod provisioning entirely
- Frontend `WasmExecutor.ts` opens a real WebSocket to `/ws/execute` for C++ execution (previously mocked)
- **7 unit tests** covering: C++ hello, C++ stdin, C++ compile error, Python hello, Python stdin, dispatcher routing, unsupported language

---

## 🧠 WASM Router & Smart Payload Routing (June 2026)

### WASM Router (`src/use_cases/wasm_router.py`)
- `is_lightweight_payload(source_code, env_type)` — heuristic engine that decides: "Do we need a K8s pod, or can we run this locally?"
- **Checks performed:**
  1. Language whitelist: only `cpp-basic`, `c-basic`, `rust-sys` qualify
  2. Heavy import detection: blocks `<thread>`, `<mutex>`, `<sys/socket.h>`, `std::net`, `tokio`
  3. Dangerous syscall patterns: regex match on `system(`, `exec(`, `popen(`, `fork(`, `fopen(`
  4. Length cap: >5000 chars → skip (needs real pod for dependencies)
- Saves cloud OpEx by avoiding K8s pod provisioning for simple "Hello World"-level programs

---

## ⚙️ C++ Sandbox Orchestrator: 13-Language Execution Engine

The core C++ processing engine (`src/cpp-processing-engine/src/`) supports **13 language strategies**:

| Language | Strategy Header | Type |
|----------|----------------|------|
| C | `CStrategy.hpp` | Native |
| C++ | `CppStrategy.hpp` | Native |
| Rust | `RustStrategy.hpp` | Native |
| Go | `GoStrategy.hpp` | Native |
| Python | `PythonStrategy.hpp` | Scripting |
| Node.js | `NodeStrategy.hpp` | Scripting |
| Java | `JavaStrategy.hpp` | JVM |
| Kotlin | (via `JavaStrategy.hpp`) | JVM |
| C# | `CSharpStrategy.hpp` | .NET |
| WASM C++ | `WasmStrategy.hpp` | WASM |
| WASM Rust | `WasmRustStrategy.hpp` | WASM |
| WASM Go | `WasmGoStrategy.hpp` | WASM |
| GUI OpenGL | (via `CppStrategy.hpp`) | GUI |

### Key Features
- **Polymorphic strategy pattern** — `SandboxOrchestrator.hpp` routes languages via `set_language()` → unique_ptr strategy dispatch
- **Interactive sessions** — `InteractiveSession.hpp` with bidirectional stdin/stdout relay for REPL-like usage
- **Process isolation** — `ProcessPipe.hpp`, `SecurityContainer.hpp` for safe subprocess management
- **No-dependency JSON** — bundled `json.hpp` (Niels Lohmann) for config parsing
- **13,222 bytes of main.cpp** orchestrating everything

---

## 🌐 Environment Orchestrator

A standalone FastAPI service (`src/environment-orchestrator/`) that manages the full lifecycle of sandbox pods.

### Architecture
- **Clean Architecture** — domain ports (`ISandboxProvisioner`, `IEngineClient`, `ILockManager`), adapters, services
- **Dual provisioners** — `K8sProvisionerAdapter` for algorithm pods, `GuiProvisionerAdapter` for GUI desktop environments
- **Redis-backed** — execution queue, Pub/Sub status relay, distributed locks

### Worker (`src/worker.py`)
- **Async worker loop** — `blpop` on Redis execution queue, zero CPU waste
- **Bounded concurrency** — semaphore-limited to `MAX_CONCURRENT_TASKS` (default 50) for backpressure
- **Batch mode** — provision pod → HTTP POST code → collect result → publish status → cleanup pod
- **Interactive mode** — provision pod → WebSocket relay stdin/stdout bidirectionally via Redis PubSub
- **Postmortem extraction** — on failure, extracts pod logs before cleanup for debugging

### Execution Service
- 10-retry pod IP resolution with 100ms backoff
- `acquire_lock` / `release_lock` via Redis for concurrent contention prevention
- Debug mode (`DEBUG_MODE=true`) keeps failed pods alive for forensics

### API Endpoints
- `POST /api/v1/orchestrate/provision` — allocate sandbox
- `GET /api/v1/orchestrate/status/{pod_name}` — check readiness
- `POST /api/v1/orchestrate/execute` — inject code and return results

### Adapters
- `RedisLockAdapter` — distributed locking
- `K8sProvisionerAdapter` — K8s API pod lifecycle (create, get IP, logs, delete)
- `GuiProvisionerAdapter` — GUI desktop provisioning
- `HttpExecutorAdapter` — HTTP communication with sandbox pods
- `WebSocketRelayAdapter` — interactive session relay

---

## 🏗️ Custom Pod Architecture (Teacher-Defined Environments)

Teachers can create **custom sandbox environments** for their courses.

- `POST /api/v1/teacher/env/customize` — create a custom pod spec from a base image
- `PodCatalogORM.custom_env_id` — identifies custom pods
- `PodCatalogORM.owner_faculty_id` — ownership enforcement: only enrolled students can access
- `PodCatalogORM.custom_init_script` — pre-install packages, set up files
- **Access control** — WebSocket gateway checks enrollment against `owner_faculty_id` before allowing execution

---

## 💳 Billing & Compute Credits System

A usage-based billing model that tracks compute consumption per tenant.

- **Tenant credit pool** — `TenantORM.compute_credits` float field, default 1000.0
- **Per-execution deduction** — formula: `max(0.01, (execution_time_ms / 1000) * pod_base_cost)`
- **Transaction ledger** — `BillingTransactionORM` records task_id, pod_id, credits_deducted, execution_time_ms for full audit trail
- **Auto-deduction** — WebSocket execution handler calls `_deduct_credits()` on completion
- **Subscription tiers** — `TenantORM.subscription_tier` (Starter / Basic / Pro / Enterprise)
- **Billing API** — `GET /api/v1/academic/billing/credits` — returns balance + last 20 transactions

---

## 🗄️ Database & Multi-Tenancy

PostgreSQL-backed with hierarchical multi-tenancy support.

- **LTree paths** — `TenantORM.path` and `UserORM.tenant_path` using `sqlalchemy_utils.LtreeType` for hierarchical queries (`@>` operator)
- **UUIDv7** — time-ordered primary keys via `uuid7()` for clustered index performance
- **Enums** — `UserRole`, `TenantType`, `EnrollmentStatus`, `AssignmentStatus`, `SubmissionStatus`
- **Relationships** — Tenants → Users → Enrollments → CourseOfferings → Assignments → Submissions → BillingTransactions
- **Prometheus metrics** — `polyglot_pod_spawns_total` counter and `polyglot_code_execution_seconds` histogram exposed at `/metrics`

---

## 🖥️ Frontend Web Application

### React + Zustand Workspace
- `workspaceStore.ts` — Zustand store managing code, language, terminal output with simple mutations
- Code editor + terminal interface in `student_workspace.html` for writing and running code
- Pyodide in-browser Python execution (`WasmExecutor.runPython()`)

### Static HTML Pages
- **`login.html`** — email/password login form, registration mode, JWT token management, demo presets
- **`student_workspace.html`** — code editor, language selector, run button, terminal output panel
- **`teacher_dashboard.html`** — course management, assignment creation, submission review
- **`api.js`** — API client with JWT Bearer headers, enrollment/assignment/grading calls

### C++ Execution via WebSocket
- `WasmExecutor.runCpp()` opens WebSocket → server compiles + runs → stdout/stderr displayed in terminal

---

## 🧪 Testing & Quality Assurance

### Unit Tests (19 passing)
| Test Suite | Tests | What It Covers |
|-----------|-------|----------------|
| `test_auth_service.py` | 3 | bcrypt hash/verify, JWT create/decode, invalid token rejection |
| `test_enrollment_use_case.py` | 3 | successful enrollment, capacity enforcement, duplicate detection |
| `test_grader_service.py` | 6 | C++ all-pass/fail, Python pass, empty tests, empty source, compile error |
| `test_local_executor.py` | 7 | C++ hello/stdin/compile-error, Python hello/stdin, dispatch routing, unsupported lang |

### Integration Tests (5, require PostgreSQL)
- `test_integration.py` — register+login, wrong password, demo login, correct/wrong code submission

### Performance Tests
- `tests/hybrid_benchmark_test.py` — multi-language execution benchmarking
- `tests/performance/locustfile.py` — Locust load testing
- `tests/performance/k6_websocket_test.js` — K6 WebSocket stress testing

### E2E Tests
- `tests/e2e/test_frontend_mimic.py` — browser-emulated user flows
- `test_e2e_gauntlet.py` (root) — 13-language security gauntlet

---

## 🔄 CI/CD & Infrastructure

### GitHub Actions (4 workflows, all warnings resolved)
- **`ci.yml`** — build + test pipeline
- **`unit-tests.yml`** — dedicated unit test runner
- **`integration-e2e.yml`** — integration + E2E test suite
- **`security-scans.yml`** — CodeQL security scanning
- **All actions updated:** checkout `v4→v5`, setup-python `v4→v5`, setup-node `v4→v5`, CodeQL SARIF upload `v2→v3`
- **Permissions fix:** added `security-events: write` to security workflow

### Docker (10 container images)
| Image | Dockerfile | Purpose |
|-------|-----------|---------|
| `polyglot-base-pod` | `docker/base/base-pod.Dockerfile` | Base OS + toolchain |
| `eci-cpp-engine` | `docker/runtime/cpp-pod.Dockerfile` | C/C++/Rust/Go runtime |
| `eci-python-engine` | `docker/runtime/python-pod.Dockerfile` | Python/Node.js runtime |
| `eci-jvm-engine` | `docker/runtime/java-pod.Dockerfile` | Java/Kotlin runtime |
| `eci-dotnet-engine` | `docker/runtime/csharp-pod.Dockerfile` | C# runtime |
| `eci-gateway` | `docker/dev/Dockerfile` | API Gateway |
| `eci-gui-engine` | `src/gui-processing-engine/Dockerfile.gui` | GUI desktop sandbox |
| `eci-orchestrator` | (via Makefile) | Environment orchestrator |

### Docker Compose (3 environments)
- `docker-compose.dev.yml` — local development
- `docker-compose.prod.yml` — production deployment
- `docker-compose.obs.yml` — observability stack (Prometheus, Grafana, Loki, Tempo)

### Kubernetes (8 manifests + 1 DaemonSet)
- Redis deployment + service
- Sandbox network policy (isolation)
- GUI engine deployment
- Pre-puller DaemonSet (image cache warming)
- 8 pre-warmed engine deployments (cpp, python, jvm, dotnet, go, rust, node, wasm, wasm-rust, wasm-go, gui)
- Garbage collector CronJob for orphaned pods
- ECI cluster deployment spec

### Helm Chart
- `helm/ai-platform/` — Chart.yaml + values.yaml for K8s deployment

### Makefile (203 lines)
- `build-local` — parallel Docker builds (3 batches), timestamp tagged
- `deploy-local` — zero-downtime rollout of all 11+ deployments
- `deploy-cloud` — GHCR registry-based cloud deployment
- `all` / `all-local` — smart hybrid: try cloud, fall back to local
- `dev-tunnel` / `dev-gateway` / `dev-orchestrator` — hot-reload dev workflow
- `tst` — seed DB + run e2e gauntlet
- `clean-images` / `clean-pods` — garbage collection

---

## 🖥️ GUI Desktop Engine

Students can provision **full desktop environments** with OpenGL support for graphical programming assignments.

- `src/gui-processing-engine/gui_server.py` — FAST API + WebSocket server for desktop streaming
- `src/gui-processing-engine/start_desktop.sh` — launches Xvfb + OpenBox + x11vnc
- `GuiProvisionerAdapter` — provisions GUI pods with VNC access
- K8s manifest: `06-gui-engine-deployment.yaml`

---

## 🔧 Key Technical Decisions

| Decision | Rationale |
|----------|-----------|
| bcrypt direct (not passlib) | passlib has Python 3.14 backend detection issues |
| STARTUPINFO + CREATE_NO_WINDOW | fixes `[WinError 6]` handle inheritance bug under pytest on Windows |
| Zero CPU waste worker | `blpop` on Redis queue instead of polling |
| UUIDv7 primary keys | time-ordered → clustered index performance, no fragmentation |
| LTree for multi-tenancy | hierarchical tenant queries via `@>` operator |
| Hidden test cases as JSON string | simple, no separate test case table needed |
| WASM router heuristic | avoids K8s pod provisioning cost for trivial programs |
| Hybrid cloud/local tag strategy | timestamp tags for local dev, Git SHA for cloud deployment traceability |
