# Software Requirement Specification (SRS)
## Polyglot Microservices Platform

### 1. Introduction
This Software Requirement Specification (SRS) outlines the technical specifications, system architecture, and operational behaviors of the Polyglot Microservices Platform. This platform is an industry-grade code execution and Capture The Flag (CTF) engine designed to orchestrate ephemeral sandboxes.

### 2. System Architecture

```mermaid
flowchart TD
    Client["Web Browser / Client (WASM + React)"]
    Auth["Auth Layer (OAuth2/JWT)"]
    Gateway["API Gateway / Router"]
    Queue["Redis Queue"]
    DB[(PostgreSQL - Multi-Tenant DB)]
    Orchestrator["Environment Orchestrator"]
    K8s["Kubernetes Control Plane"]
    Sandbox["Pre-Warmed Sandbox Pods / GPU Clusters"]
    
    Client <-->|WS / HTTP| Auth
    Auth <--> Gateway
    Gateway <-->|Reads/Writes| DB
    Gateway <-->|Redis Pub/Sub| Queue
    Queue <-->|Orchestration| Orchestrator
    Orchestrator <-->|K8s API| K8s
    K8s -->|Provisions| Sandbox
    Orchestrator <-->|HTTP POST| Sandbox
```

#### 2.1 Microservices Components
1. **Frontend & Auth Layer (`src/frontend/`)**
   - **Role:** Multi-tenant dashboard, Google Classroom features, WASM execution, and Identity management.
   - **Stack:** React/Vite, xterm.js, WebAssembly (emcc), OAuth2 (Keycloak/Supabase).

2. **API Gateway (`src/api-gateway/`)**
   - **Role:** Ingress controller, WebSocket manager, Auth Validator.
   - **Stack:** Python, FastAPI, WebSockets, Redis, PostgreSQL (Alembic).
   - **Flow:** Validates JWTs, routes lightweight tasks to WASM, pushes heavy jobs to Redis `execution_queue`, manages relational data (Assignments, Billing).

2. **Environment Orchestrator (`src/environment-orchestrator/`)**
   - **Role:** K8s resource manager following Clean Architecture.
   - **Stack:** Python, `kubernetes` client, `tenacity`, Redis.
   - **Flow:** Pops jobs from Redis, claims pre-warmed idle pods via K8s API, forwards code to the Sandbox, returns results.

3. **Core Processing Engine / Sandbox (`src/cpp-processing-engine/`)**
   - **Role:** Immutable execution container.
   - **Stack:** C++17, Linux Namespaces (`unshare`), Seccomp-bpf, `httplib`.
   - **Flow:** Creates RAM disk (`tmpfs`), drops root privileges, enforces `setrlimit`, executes code via `fork()`/`exec`, captures I/O streams.

### 3. Interface Requirements
* **API Gateway WebSockets:** Must accept connections at `ws://<host>/ws/execute`. Must accept JSON payloads validated via OAuth2 JWT containing `tenant_id`, `student_id`, `language`, `source_code`, and `stdin`.
* **Database Interface:** Services must utilize ORM/Alembic for interacting with the Multi-Tenant PostgreSQL database.
* **Sandbox HTTP API:** Must expose an internal HTTP endpoint on port `8080` to receive execution instructions from the Orchestrator.
* **Internal Routing:** Services must utilize Kubernetes CoreDNS for discovery.

### 4. Security Requirements (Zero-Trust Sandbox)
1. **Process Isolation:** The C++ engine must use `unshare(CLONE_NEWNS)` to create private mount namespaces.
2. **System Call Filtering:** Must apply `seccomp` filters to block networking and unauthorized syscalls from the child process.
3. **Privilege Dropping:** Child processes executing student code must run as an unprivileged user (`setuid(10002)`).
4. **Resource Constraints:**
   - Memory (`RLIMIT_AS`): Max 512MB
   - CPU Time (`RLIMIT_CPU`): Max 5 seconds
   - File Output (`RLIMIT_FSIZE`): Max 1MB
5. **Network Policies:** The `eci-sandboxes` namespace must have an egress policy denying all outbound internet access to prevent reverse shells.

### 5. Performance & Scalability Requirements
1. **Zero Cold-Start:** Must maintain a pool of 3 replicas per language engine (`prewarmed-cpp-engine`, `prewarmed-python-engine`, etc.) to ensure sub-50ms provisioning.
2. **Stale Pod Mitigation:** K8s must use TCP Socket Liveness Probes on port `8080`. Containers failing 3 pings (30s) must be automatically restarted.

### 6. Adding a New Language Workflow (Open/Closed Principle)
1. **Strategy Extension:** Create a new `[Lang]Strategy.hpp` inheriting from `BaseStrategy` (implementing `get_compile_command()` and `get_execute_command()`).
2. **Docker Extension:** Add a new multi-stage build to `Dockerfile.engine` installing the minimal language runtime.
3. **K8s Extension:** Add the language to the `env_mapping` in `k8s_manager.py` and duplicate a deployment block in `08-prewarmed-engines.yaml`.
