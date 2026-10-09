# 📚 Polyglot Microservices Platform: Comprehensive Role-Based Master Document

> This master document synthesizes all active documentation across the repository, categorized by the roles responsible for them.

---

## 🧑‍💻 Role Perspective: Product Manager (PM) & Business Strategy

*This section aggregates knowledge critical for the **Product Manager (PM) & Business Strategy** function.*

### 📄 Source: `ACHIEVEMENTS.md`
**Path:** `e:\Cores of ACE\polyglot-microservices-platform\ACHIEVEMENTS.md`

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

### 📄 Source: `BRS.md`
**Path:** `e:\Cores of ACE\polyglot-microservices-platform\BRS.md`

# Business Requirement Specification (BRS)
## Polyglot Microservices Platform (Curriculum-Aware Academic Cloud Infrastructure)

### 1. Executive Summary
The Polyglot Microservices Platform is a "Curriculum-Aware Academic Cloud Infrastructure" designed to support the entire university computer science and engineering curriculum. It provides a secure, zero-trust, high-performance backend capable of executing untrusted student code natively. By leveraging Kubernetes and a microservices architecture, the system guarantees that the web frontend, API routing layer, and execution layer remain strictly decoupled, ensuring massive scalability and complete isolation.

### 2. Business Objectives
* **Zero-Trust Security:** Safely execute untrusted student code without risking the host infrastructure. Prevent process isolation breaks, data exfiltration, and resource starvation.
* **Massive Scalability (Zero Noisy Neighbors):** Eliminate shared-resource degradation. If one student writes an infinite loop, it must only crash their isolated 128MB container, not affect the platform.
* **EdTech SaaS Monetization & Multi-Tenancy:** Operate as a robust B2B/B2C SaaS/PaaS platform. Support subscription billing (Monthly/Yearly/Half-Yearly) with strict tenant data isolation.
* **Classroom Management:** Provide full Google Classroom-style functionality (Assignments, Announcements, Student Streams, Auto-Grading) seamlessly integrated with the code execution engine.
* **Cost-Effective Operations:** Drive infrastructure costs down. Shift standard algorithmic execution to WebAssembly (WASM) on the client side, retaining heavy ML/GPU tasks for cloud execution.
* **Universal Curriculum Support:** Support every language and environment needed for a CS degree, including:
  * Standard Compute: Python, C/C++, Java, Go, Rust
  * Web Technologies: Node.js, HTML/CSS/JS
  * Specialized Workloads: OpenGL, Arduino/Embedded C, R, GPU Clusters for AI/ML
  * Databases: SQLite, PostgreSQL

### 3. Target Audience & Stakeholders
* **Primary Users:** University Students (executing code, taking practical exams, participating in CTFs).
* **Secondary Users:** Course Instructors & Administrators (creating assignments, automated grading, plagiarism detection).
* **Stakeholders:** University IT Departments, EdTech Product Managers, Chief Technology Officers (CTOs).

### 4. Functional Requirements
* **Classroom & Event Organization:** The system must provide real-time dashboards for course management, CTF (Capture The Flag) events, and competitive programming scoreboards.
* **Dynamic Environment Provisioning:** The system must dynamically provision isolated cloud sandboxes or route lightweight tasks to local WASM engines.
* **Interactive Code Execution:** The system must support real-time, interactive code execution via WebSockets and `xterm.js` terminals.
* **Multi-Language Support:** The system must intelligently route execution based on language (C++, Python, Java, etc.) to the correct pre-warmed pod or WASM container.
* **SaaS Billing & Auth:** The system must support tiered billing models and secure role-based access control (RBAC) for Students, Instructors, and Admins.

### 5. Non-Functional Requirements
* **Performance (Zero Cold-Start):** Sandbox provisioning must take < 50ms. Achieved via pre-warmed Kubernetes pod pools.
* **Security (Defense in Depth):** Implement Linux `cgroups`, `setrlimit` resource capping, Privilege dropping (`setuid`), and Seccomp-bpf system call filtering.
* **Reliability (Stale Pod Mitigation):** Implement TCP socket liveness probes to automatically kill and replace frozen containers after 30 seconds.
* **Extensibility (Open/Closed Principle):** Adding a new language must only require implementing a new strategy class without modifying the core orchestrator logic.

### 6. High-Level Project Phasing
* **Phase 1-5:** Core Sandbox Development, Dockerization, K8s Architecture, Clean Architecture Implementation.
* **Phase 6:** Orchestrator Development, K8s Dynamic Provisioning, WebSocket Streaming, Network Mesh Fixes.
* **Phase 7 (Current/Next):** Next.js Web UI, WASM/Hybrid Execution Shift, Multi-Tenant Testing Dashboards.


---

### 📄 Source: `PROGRESS_FROM_START.md`
**Path:** `e:\Cores of ACE\polyglot-microservices-platform\PROGRESS_FROM_START.md`

# Progress From Start (Project History)
## Polyglot Microservices Platform

This document tracks the cumulative progress, milestones, and technical debt resolutions achieved across all phases of the Polyglot Microservices Platform lifecycle.

### Phase 1-5: Core Architecture & Secure Sandbox (Completed)
- **Docker & Kubernetes Integration:** Established the base containerization strategy.
- **Clean Architecture Implementation:** Designed the API Gateway and Environment Orchestrator using domain-driven entities and strict separation of concerns.
- **Secure C++ Sandbox Execution:** 
  - Built the `cpp-processing-engine` utilizing C++17, Linux namespaces (`unshare`), and `seccomp-bpf`.
  - Implemented the Strategy Pattern (`IExecutionStrategy`) for adding new language executors.
  - Successfully enforced process limits (`RLIMIT_AS`, `RLIMIT_CPU`) and privilege drops (`setuid`).
  - Implemented RAM disks (`tmpfs`) to securely handle intermediate execution files without SSD degradation.

### Phase 6: Orchestrator & Local Integration (Completed)
- **Zero Cold-Start Provisioning:** Implemented a pre-warmed pod pool (`08-prewarmed-engines.yaml`) reducing latency to < 50ms.
- **WebSocket Streaming:** Upgraded the API gateway to accept WebSocket payloads and stream raw execution stdout/stderr in real-time.
- **Stale Pod Mitigation:** 
  - Reduced the engine replicas from 14 to 12.
  - Implemented TCP Socket Liveness Probes on port `8080` to automatically kill and replace frozen containers (e.g., student infinite loops) after 30 seconds.
- **Architectural Friction Fixes:**
  - Resolved K8s `getaddrinfo` failures by migrating microservices from the Host OS (Windows) to cluster-internal DNS.
  - Resolved C++ Engine "Silent Deaths" by patching absolute binary paths and output stream capture.
  - Resolved Virtual Memory Choke by increasing `RLIMIT_AS` from 128MB to 512MB to support modern interpreters like Python 3.

### Phase 7: Web UI & Shift to WASM/Hybrid Execution (In Progress)
- **Playwright E2E Testing:** Developing a headless browser testing suite to stress-test the WebSocket infrastructure automatically.
- **WASM Client-Side Shift (Planned):** Transitioning standard algorithmic C++ and Rust execution from backend server pods to client-side WebAssembly (`emcc`). This will drastically reduce server costs while preserving the cloud sandbox for heavy ML/GPU tasks.
- **Multi-Tenant Dashboard:** Upgrading `interactive_terminal.html` into a fully tabbed Multi-Tenant Simulator to test concurrent execution capabilities from the frontend.

### Final Verification Status
- The cluster is fully verified. `make all-local` successfully builds all images. Kubernetes automatically rolls out the 12 sandbox pods, and they are fully self-healing and impervious to resource starvation.


---

### 📄 Source: `PROJECT_ANATOMY.md`
**Path:** `e:\Cores of ACE\polyglot-microservices-platform\PROJECT_ANATOMY.md`

# 🧠 Polyglot Microservices Platform: Complete Project Anatomy

This document provides a comprehensive, "nari-nokkhotro" (inside-out) breakdown of the entire platform, the file system structure, microservices architecture, and execution flow.

---

## 📂 1. High-Level File System Structure
The project is built as a cloud-native monorepo inside `/e/Cores of ACE/polyglot-microservices-platform`.

```text
📦 polyglot-microservices-platform
 ┣ 📂 k8s/                     # Kubernetes Manifests (Deployments, Services, RBAC, NetworkPolicies)
 ┣ 📂 src/                     # Core Microservices Source Code
 ┃  ┣ 📂 api-gateway/          # FastAPI Gateway (WebSockets, Redis Queueing, Auth)
 ┃  ┣ 📂 environment-orchestrator/ # Python Clean-Architecture Orchestrator (K8s Pod Manager)
 ┃  ┣ 📂 cpp-processing-engine/ # C++ Core Execution Engine (Seccomp, RAM Disk, JIT)
 ┃  ┣ 📂 ai-worker/            # AI analysis/hint generation (Future Phase)
 ┃  ┗ 📂 java-reporting-service/ # Analytics and Reporting Service
 ┣ 📜 Makefile                 # Hybrid CI/CD Script (Build, Tag, Deploy to Local/Cloud)
 ┣ 📜 test_e2e_gauntlet.py     # End-to-End WebSocket Testing Script (Stress Test & Hacker Payloads)
 ┗ 📜 docker-compose.yml       # Local development (Legacy/Partial fallback)
```

---

## 🏗️ 2. Microservices Breakdown

### 2.1 API Gateway (`src/api-gateway/`)
* **Role:** The entry point for all users (Frontend).
* **Tech Stack:** Python, FastAPI, WebSockets, Redis.
* **Flow:**
  1. Accepts WebSocket connection at `ws://<host>/ws/execute`.
  2. Receives JSON payload (student_id, language, source_code, stdin).
  3. Pushes the job to a Redis Queue (`execution_queue`).
  4. Uses Redis Pub/Sub (`task_status_<uuid>`) to stream real-time execution results back to the browser.

### 2.2 Environment Orchestrator (`src/environment-orchestrator/`)
* **Role:** The "Brain" that manages Kubernetes resources. Strictly follows **Clean Architecture**.
* **Tech Stack:** Python, `kubernetes` client, `tenacity` (Circuit Breakers), Redis.
* **Directory Structure:**
  * `domain/ports.py`: Interfaces (`ISandboxProvisioner`, `IEngineClient`, `ILockManager`).
  * `adapters/`: 
    - `redis_lock_adapter.py`: Redis distributed locks.
    - `k8s_provisioner_adapter.py`: Claims pre-warmed pods and injects labels.
    - `http_executor_adapter.py`: Sends code to the C++ Engine via HTTP.
  * `services/execution_service.py`: Orchestrates the provision -> execute -> cleanup lifecycle.
  * `worker.py`: Runs a background loop, pulling jobs from Redis and passing them to `ExecutionService`.

### 2.3 Core Processing Engine (`src/cpp-processing-engine/`)
* **Role:** The heart of the platform. Executes untrusted user code.
* **Tech Stack:** C++17, Linux Namespaces (`unshare`), Seccomp-bpf, `httplib`.
* **Strategy Pattern Structure:**
  * `IExecutionStrategy.hpp`: Interface for language executors.
  * `BaseStrategy.hpp`: Handles the RAM Disk logic, JIT caching, compilation, and execution using `fork()`.
  * `CppStrategy.hpp`, `PythonStrategy.hpp`, `JavaStrategy.hpp`, etc.: Language-specific implementations.
* **Security Container (`SecurityContainer.hpp`):**
  * `applySecurityPolicies()`: Sets `prctl` limits (RAM: 256MB, CPU: 5s, Output: 1MB).
  * Applies **Seccomp** filters to block networking and unauthorized syscalls.
  * Masks sensitive directories (`/var/run/secrets`, `/app`) with `tmpfs` mounts to prevent data exfiltration.

### 2.4 Pre-Warmed K8s Pool (`k8s/08-prewarmed-engines.yaml`)
* **Role:** Reduces cold-start latency from ~3 seconds to <50ms.
* **Mechanism:** Maintains a constant pool (e.g., 3 replicas) of idle engines. The Orchestrator grabs an idle pod, uses it once, and immediately deletes it. Kubernetes automatically spins up a replacement.
* **Image Pre-pulling:** Uses a `DaemonSet` to force every Kubernetes node to cache the Docker images, ensuring blazing-fast pod respawns.

---

## 🔄 3. End-to-End Data Flow ("The Happy Path")

1. **User Types Code:** User hits "Run" on the frontend.
2. **Gateway:** The FastAPI Gateway receives the payload via WebSocket. It assigns a UUID and pushes `{task_data}` to Redis list `execution_queue`.
3. **Orchestrator Worker:** `worker.py` (running in K8s) pops the task from Redis.
4. **Provisioning:** `ExecutionService` asks `K8sProvisionerAdapter` for a pod. It searches for a pod with label `status=idle`, updates it to `status=busy`, and returns the Pod IP.
5. **Execution:** `HttpExecutorAdapter` POSTs the code to the Pod IP (C++ Engine) on port `8080`.
6. **Engine Security:** C++ Engine applies `unshare(CLONE_NEWNS)` to create a private mount namespace, mounts a `tmpfs` RAM disk at `/tmp`, and writes the code there.
7. **Compilation/Run:** The `BaseStrategy` compiles (if needed) and forks a child process. The child applies `seccomp` limits, drops root privileges (`setuid(10002)`), and runs the code.
8. **Result Streaming:** Output is captured via `stdout/stderr` pipes, sent back as JSON to the Orchestrator.
9. **Cleanup:** Orchestrator deletes the pod to guarantee a pristine state for the next run.
10. **Delivery:** Orchestrator pushes results to Redis Pub/Sub, and Gateway pushes it to the User's WebSocket.

---

## 🚀 4. Current State & Future Roadmap
* **Current State:** 
  - Zero Cold-Start Kubernetes provisioning is 100% operational.
  - Zero-Trust Security (Mount namespaces + Seccomp) is validated against Hacker Payloads.
  - Orchestrator uses Clean Architecture and Circuit Breakers.
  - Batch / Standard Execution works perfectly (Average 1.6s E2E latency).
* **Next Steps:**
  - **Hybrid Interactive I/O:** Implementing Client-Side WebAssembly (WASM) for C/C++/Rust, and Server-Side POSIX PTY WebSockets for Python/Java to support real-time inputs (e.g., `cin >> x`).


---

### 📄 Source: `ROADMAP_SOURCE_OF_TRUTH.md`
**Path:** `e:\Cores of ACE\polyglot-microservices-platform\ROADMAP_SOURCE_OF_TRUTH.md`

# 🚀 The Ultimate Source of Truth: EdTech SaaS/PaaS Platform

This document is the "Mother of All Infos" (সব ইনফোর বাপ/মা). It contains the absolute, unchangeable, industry-grade roadmap, architectural decisions, SDLC/STLC methodologies, and tech stack justifications required to build the Polyglot Microservices EdTech Platform.

---

## 1. Business Requirement Specification (BRS) Summary
**Product Vision:** A Curriculum-Aware Academic Cloud Infrastructure functioning as a highly scalable B2B/B2C SaaS platform.
**Target Audience:** Universities, Educators, and CS Students globally (Starting in Dhaka, BD).
**Core Value Proposition:** Consolidating Code Execution, Google Classroom-style Monitoring, and CTF/CP Event Hosting into a single, zero-trust, high-performance ecosystem.
**Monetization Strategy:** Multi-Tier Subscription Billing (Monthly/Half-Yearly/Yearly) based on resource consumption (CPU/GPU hours) and tenant (University) size.

## 2. Software Requirement Specification (SRS) Summary
**System Paradigm:** Event-driven, Hybrid-Execution Polyglot Microservices architecture deployed on Kubernetes.
**Security Standard:** Zero-Trust. Complete tenant isolation via PostgreSQL Row-Level Security (RLS) and K8s namespace/pod isolation via Linux `unshare` and `seccomp-bpf`.
**Performance Standard:** Zero Cold-Start provisioning (<50ms) for sandboxes; zero noisy-neighbor degradation.
**The 3 Core Pillars:**
1. *Classroom Actions:* Auth, Assignments, Auto-Grading (Hybrid), Monitored Exams, WASM-driven Notebooks.
2. *Dev Workspace:* Full Cloud IDE (Monaco), GitHub Sync, Hybrid Execution (WASM for light, K8s for heavy tasks).
3. *Events Organizer:* Real-time CP scoreboards, dynamically provisioned K8s isolated pods for CTF vulnerable targets.

---

## 3. Comprehensive Tech Stack & Justifications (The 'Why')

### 🔹 Frontend Layer
*   **Framework:** `React.js` + `Vite` (Why: Blazing fast HMR, massive ecosystem, component reusability).
*   **State Management:** `Zustand` or `Redux Toolkit` (Why: Predictable global state for complex IDE features).
*   **Code Editor:** `Monaco Editor` (Why: Same engine as VS Code, industry standard for browser IDEs).
*   **Terminal:** `xterm.js` (Why: Full ANSI support, integrates perfectly with WebSockets).
*   **Client-Side Execution:** `WebAssembly (Pyodide/emcc)` (Why: Drastically cuts cloud costs by executing standard algorithms directly in the user's browser).

### 🔹 Backend & API Layer
*   **API Gateway & Router:** `FastAPI` (Python) or `Go` (Why: FastAPI handles WebSockets brilliantly; Go might be used later for ultra-high concurrency SaaS scaling).
*   **Auth & Identity:** `OAuth2 + Keycloak/Supabase` (Why: Enterprise-grade identity management, built-in RBAC, JWT validation, SSO for Universities).

### 🔹 Execution & Processing Layer (The Sandbox)
*   **Core Engine:** `C++17` (Why: Bare-metal performance, manual memory management, direct access to Linux kernel syscalls for sandboxing).
*   **Security Mechanisms:** `Linux Namespaces`, `cgroups`, `seccomp-bpf`, `setrlimit` (Why: Absolute defense-in-depth preventing container breakouts and fork bombs).

### 🔹 Database & Messaging Layer
*   **Relational DB:** `PostgreSQL` (Why: Unmatched reliability, supports Row-Level Security for Multi-Tenancy, advanced JSONB indexing).
*   **In-Memory / Queue:** `Redis` (Why: Sub-millisecond latency for WebSocket pub/sub and high-speed job queuing).
*   **Message Broker (Future):** `Apache Kafka` (Why: For event-driven microservices scaling when traffic hits millions of events).

### 🔹 DevOps, Cloud & Infrastructure
*   **Orchestration:** `Kubernetes (K8s)` (Why: The industry standard for self-healing, scaling, and managing microservices).
*   **Package Management:** `Helm` (Why: Version-controlled deployments of complex K8s manifest trees).
*   **CI/CD:** `GitHub Actions` (Why: Deep integration with the codebase, fast parallel runners).
*   **Observability:** `Prometheus` + `Grafana` (Why: Real-time scraping of K8s metrics, crucial for FinOps and scaling pre-warmed pods).

---

## 4. End-to-End (E2E) Development Roadmap

### ✅ Phase 1: The Foundation (Completed)
- Clean architecture layout, Secure C++ sandbox, Dockerization, base Kubernetes setup.

### 🔄 Phase 2: Engine Maturation (Currently Integrating)
- Orchestrator logic, Pre-warmed pods, WebSocket streaming, K8s CoreDNS internal routing.

### 🚀 Phase 3: SaaS Transformation (Immediate Next Steps)
1.  **Identity & DB:** Deploy PostgreSQL, implement Alembic migrations, integrate Keycloak/Supabase Auth layer.
2.  **API Gateway Overhaul:** Implement JWT validation, Tenant ID injection, and WASM routing logic.
3.  **Frontend Scaffold:** Build the React/Vite Multi-Tenant Dashboard and Dev Workspace UI.

### 🌟 Phase 4: Classroom & Events
1.  **Auto-Grader:** Implement the Hidden Test Case I/O matching pipeline.
2.  **CTF Engine:** Develop the dynamic vulnerable pod provisioning system.
3.  **Billing:** Integrate Stripe/Paddle for subscription management.

---

## 5. Software Development Life Cycle (SDLC)
We strictly follow an **Agile / CI-CD Driven GitFlow** methodology.
1.  **Requirement / Ticket:** Managed via Jira/Linear (e.g., "Implement Auto-Grader").
2.  **Branching:** `feature/auto-grader` branched from `develop`.
3.  **Development:** AI Squads / Solo Dev writes code following SOLID principles.
4.  **Pull Request (PR):** Automated CI runs linting, formatting, and unit tests.
5.  **Code Review:** `bknd-sq2` reviews code for security and performance bottlenecks.
6.  **Merge & Deploy:** Merged to `develop` -> Staging Deploy -> Tested -> Merged to `main` -> Production Deploy.

---

## 6. Software Testing Life Cycle (STLC)
Testing is not an afterthought; it is integrated into the CI/CD pipeline.
1.  **Unit Testing:** (e.g., `pytest` for Python, `GTest` for C++). Runs on every commit. Tests individual functions/classes.
2.  **Integration Testing:** Tests communication between API Gateway and Redis/PostgreSQL.
3.  **Contract Testing:** Ensures the Frontend React app expects the exact JSON payload the FastAPI backend delivers.
4.  **E2E (End-to-End) Testing:** `Playwright` simulates a real student logging in, opening a workspace, typing code, and receiving WebSocket output.
5.  **Security / Pen Testing:** Automated vulnerability scanning of Docker images and fuzzing the C++ Sandbox syscall filters.
6.  **Performance Testing:** `k6` or `Locust` simulating 10,000 concurrent student WebSocket connections to stress-test the pre-warmed pod pool.

---

## 7. AI Squad Deployments (The Enterprise Team)
*   **`clvl_squad` (Architects):** Owns this Source of Truth. Dictates SDLC, FinOps, and Multi-Tenant policies.
*   **`devops_squad` (Infra/Sec):** Owns STLC (Testing), GitHub Actions, Kubernetes clusters, and Prometheus observability.
*   **`frontend_squad` (UI/UX):** Owns the React Application, WASM browser execution, and xterm.js UI state.
*   **`backend_db_squad` (Backend/Data):** Owns PostgreSQL, FastAPI, C++ Sandbox security, and WebSocket pipelines.


---

### 📄 Source: `SRS.md`
**Path:** `e:\Cores of ACE\polyglot-microservices-platform\SRS.md`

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


---

### 📄 Source: `development_timeline.md`
**Path:** `e:\Cores of ACE\polyglot-microservices-platform\docs\development_timeline.md`

# Development Timeline & Success Metrics

*This document serves as the chronological source of truth for the Polyglot Microservices Platform development lifecycle. It tracks phase goals, milestones achieved, and systemic friction encountered.*

## Phase 1: Foundation & Stability (L1 Focus)
**Status**: `Completed`
**Duration**: June 2026

### 🎯 Success Goals Achieved
1. **Zero-Coupling API Gateway:** Completely removed DB dependencies (`SessionLocal`, ORMs) from the WebSocket execution path. Gateway now acts strictly as an I/O router.
2. **Dynamic Routing via Read-Aside Cache:** Orchestrator now queries Redis `pod_catalog:{env_type}` in O(1) time instead of polling PostgreSQL, effectively eliminating hardcoded magic strings.
3. **Automated Resource Reclamation (Storage GC):** Implemented a K8s CronJob that automatically identifies and deletes `Completed`/`Failed` pods to prevent node disk pressure.
4. **Backward Compatibility:** Implemented a fallback mapper in the Orchestrator to translate legacy `language` strings into standard `env_type` identifiers.

### 🐛 Key Errors & Systemic Friction
* **Windows Host vs K8s Network Boundary:** 
  * *Friction:* `seed_db.py` (running locally on Windows) could not natively communicate with the `redis-svc` inside the Kubernetes cluster.
  * *Resolution:* Shifted from unreliable local port-forwarding to using `subprocess.run` with `kubectl exec` to push cache data directly into the cluster tools, bypassing network boundary issues entirely.
* **SQLAlchemy SQLite UUID Parsing:** 
  * *Friction:* Legacy bug causing `AttributeError: 'str' object has no attribute 'hex'`.
  * *Resolution:* Converted string literals to strict `uuid.UUID` objects before ORM execution.

---

## Phase 2 & 1.5: Interactive Debugging & Automation
**Status**: `Completed`
**Duration**: June 2026

### 🎯 Success Goals Achieved
1. **Interactive Websocket Relay:** Built an advanced bi-directional relay in `worker.py` and `execution_ws.py` to forward stdin/stdout in real-time.
2. **Postmortem Extraction:** K8s provisioner automatically extracts `/tmp` and pod logs on crash.
3. **Master Dev Workflow (`make dev`):** Rebuilt local automation to handle port collisions, headless redis synchronization, and unified startup.

---

## Phase 3: The Enterprise Vision (SaaS Governance)
**Status**: `Completed`
**Duration**: June 2026

### 🎯 Success Goals Achieved
1. **Multi-Tenant Governance Schema:** Modeled `University` -> `Department` -> `Course` hierarchy with `compute_credits`.
2. **Teacher Dashboard Custom Pods API:** Implemented `POST /api/v1/teacher/env/customize` to allow faculty to create custom sandbox specifications with injected setup scripts and variable compute limits.
3. **Custom Pod Provisioning Pipeline:** Refactored the `K8sProvisionerAdapter` to dynamically scale limits based on `base_cost` and dynamically inject Kubernetes `initContainers` for faculty-provided setup commands.
4. **Intelligent WASM Offloading (Cost Saving):** Built a lightweight regex scanner (`wasm_router.py`) in the API Gateway to intercept simple standard-library payloads and redirect them to WASM processing, saving cloud execution costs.
5. **Observability Integration:** Deployed `prometheus-client` and exposed `/metrics` with custom SaaS counters like `polyglot_pod_spawns_total` and `polyglot_code_execution_seconds`.

### 🐛 Key Errors & Systemic Friction
* **Alembic SQLite Alter Constraints:** 
  * *Friction:* Alembic failed to alter column types from `NUMERIC` to `UUID` during standard autogenerate due to SQLite's lack of robust `ALTER TABLE` support.
  * *Resolution:* Resorted to dropping the schema and recreating it cleanly using `seed_db.py`, then stamping Alembic manually to `head`.

---


---

### 📄 Source: `lean_canvas.md`
**Path:** `e:\Cores of ACE\polyglot-microservices-platform\docs\lean_canvas.md`

# Lean Canvas: Polyglot EdTech Microservices Platform

## 1. Problem
*   **Schools & Bootcamps** struggle to provide secure, scalable, and multi-language interactive coding environments to students.
*   **Students** face friction setting up local development environments, leading to wasted instructional time.
*   **Instructors** lack unified analytics to track student progress, code execution errors, and engagement in real-time.

**Existing Alternatives:**
*   Replit (Generic, expensive for custom white-labeling)
*   GitHub Codespaces (Too complex for beginners)
*   Standard LMS (Canvas, Moodle) lacking native secure code execution environments.

## 2. Customer Segments
*   **B2B:** Universities, Coding Bootcamps, K-12 School Districts, Corporate Training Departments.
*   **B2C:** Independent Learners, Freelance Instructors.

**Early Adopters:**
*   Mid-sized coding bootcamps needing white-labeled, managed coding environments for their curriculum.

## 3. Unique Value Proposition (UVP)
A fully white-labeled, multi-tenant interactive coding platform that provides secure, sub-second polyglot code execution (via WASM/Containers) integrated directly into course material, enabling zero-setup learning and deep analytics.

## 4. Solution
*   **Multi-tenant Architecture:** Data isolation, custom branding, and role-based access control (RBAC) per institution.
*   **In-Browser Code Execution:** Low-latency execution via WASM and isolated backend sandboxes for heavy workloads (C++, Python, JS).
*   **Real-time Collaboration & Terminal:** WebSockets + xterm.js integration for live teaching and debugging.

## 5. Channels
*   Direct enterprise sales (Outbound to bootcamps/universities).
*   Content marketing & SEO (Technical blog posts, open-source community contributions).
*   Partnerships with existing LMS providers.

## 6. Revenue Streams
*   **B2B SaaS Subscriptions:** Tiered based on active students, compute hours, and features (Standard, Pro, Enterprise).
*   **Add-ons:** Advanced analytics, white-labeling, dedicated compute clusters.

## 7. Cost Structure
*   **Infrastructure:** Kubernetes cluster hosting, ephemeral container/WASM execution compute costs, database storage (PostgreSQL).
*   **R&D:** Engineering team (Frontend, Backend, Security, DevOps).
*   **Go-to-Market:** Sales team, marketing, customer success.

## 8. Key Metrics
*   Monthly Recurring Revenue (MRR)
*   Customer Acquisition Cost (CAC) vs. Lifetime Value (LTV)
*   Daily/Monthly Active Learners (DAU/MAU)
*   Code Execution Latency & Uptime (99.9%)

## 9. Unfair Advantage
*   Proprietary secure sandboxing engine balancing client-side WASM execution and server-side containerization for optimal cost/performance.
*   Deeply integrated Multi-Tenancy from day one, allowing seamless onboarding of new institutions.


---

### 📄 Source: `mvp_scope_matrix.md`
**Path:** `e:\Cores of ACE\polyglot-microservices-platform\docs\mvp_scope_matrix.md`

# MVP vs. Future Scope Matrix

This document outlines the priority matrix for the Polyglot EdTech Platform, categorizing features into Must-Have (MVP), Should-Have (Fast Follow), Could-Have (V2), and Won't-Have.

## 1. Authentication & Multi-Tenancy
| Feature | Phase | Description |
| :--- | :--- | :--- |
| Tenant Onboarding (SuperAdmin) | **MVP** | Manual creation of new tenants by SuperAdmin. |
| Role-Based Access Control (RBAC) | **MVP** | Student, Instructor, Tenant Admin roles. |
| JWT Authentication | **MVP** | Secure stateless authentication. |
| Self-Serve Tenant Signup | Fast Follow | Automated provisioning via Stripe checkout. |
| Single Sign-On (SAML/SSO) | V2 | Enterprise SSO for University tenants. |

## 2. Interactive Workspace
| Feature | Phase | Description |
| :--- | :--- | :--- |
| Monaco Code Editor Integration | **MVP** | Core editing experience (syntax highlighting). |
| xterm.js Terminal | **MVP** | Real-time terminal output streaming. |
| Multi-file Support | Fast Follow | Directory tree and multiple file editing. |
| Real-time Collaboration | V2 | Google Docs-style multi-player cursor editing. |

## 3. Code Execution Engine
| Feature | Phase | Description |
| :--- | :--- | :--- |
| Python & JavaScript Support | **MVP** | Server-side isolated execution. |
| C++ & Rust Support | **MVP** | Server-side compilation and execution. |
| WASM Client-side Execution | Fast Follow | Offloading execution to the browser to save compute. |
| Long-running Services | V2 | Allowing students to host full-stack web apps. |
| GPU Instances | V2 | AI/ML course execution environments. |

## 4. Course Management & Analytics
| Feature | Phase | Description |
| :--- | :--- | :--- |
| Create/Edit Tasks | **MVP** | Instructors can define coding tasks and test cases. |
| Automated Grading | **MVP** | Unit tests run against student code to determine Pass/Fail. |
| Basic Progress Dashboard | **MVP** | Instructor view of student completion status. |
| Advanced Analytics | Fast Follow | Heatmaps, time-to-completion, error rate analysis. |
| Plagiarism Detection | V2 | AST-based code similarity checking. |

## 5. Billing & Infrastructure
| Feature | Phase | Description |
| :--- | :--- | :--- |
| Tiered SaaS Billing | **MVP** | Integration with Stripe for monthly subscriptions. |
| Basic Resource Quotas | **MVP** | Hard limits on execution time and memory per tenant. |
| Usage-based Billing | Fast Follow | Charging for excess compute hours. |


---

### 📄 Source: `prd.md`
**Path:** `e:\Cores of ACE\polyglot-microservices-platform\docs\prd.md`

# Product Requirements Document (PRD)

## 1. Meta Data
*   **Product Name:** Polyglot EdTech Microservices Platform
*   **Version:** 1.0 (MVP)
*   **Target Release:** Q3 2026
*   **Status:** Draft / Approved for Sprint

## 2. Executive Summary
This platform is a B2B2C EdTech SaaS designed to empower coding bootcamps, universities, and instructors to deliver interactive programming courses. It features a scalable, secure, multi-tenant architecture providing real-time polyglot code execution, collaborative terminals, and progress analytics.

## 3. Objectives & Goals
*   Provide a zero-setup coding environment for learners.
*   Enable institutions to manage their own users, courses, and billing (Multi-Tenancy).
*   Ensure absolute security and isolation of student code execution.

## 4. User Roles & Capabilities
1.  **Platform SuperAdmin:** Manages tenant onboarding, global billing, and platform health.
2.  **Tenant Admin (Institution Level):** Manages institution branding, instructors, billing plan, and global student access.
3.  **Instructor:** Creates courses, assigns interactive coding tasks, reviews student code, and views analytics.
4.  **Student (Learner):** Solves coding challenges, interacts with the integrated terminal, and tracks personal progress.

## 5. Core Features & Requirements

### 5.1 Multi-Tenancy & Auth
*   **Requirement:** Isolate data across institutions (Tenants).
*   **Implementation:** Row-level security (RLS) in PostgreSQL / schema-per-tenant, combined with JWT-based authentication.
*   **Features:** Custom subdomains (e.g., `bootcamp.edtech.com`), white-labeling (logo, colors).

### 5.2 Interactive Coding Workspace (Frontend)
*   **Requirement:** A Monaco-based code editor and an integrated terminal.
*   **Implementation:** React/Vue frontend, Monaco Editor, xterm.js for terminal UI.
*   **Features:** Syntax highlighting for Python, JS, C++, Rust; real-time linter feedback.

### 5.3 Code Execution Engine (Backend)
*   **Requirement:** Secure, fast, and scalable execution of untrusted student code.
*   **Implementation:** 
    *   *Tier 1 (Client):* WebAssembly (WASM) for lightweight in-browser execution where possible.
    *   *Tier 2 (Server):* Ephemeral isolated containers via Kubernetes/Docker managed by FastAPI & WebSockets.
*   **Features:** Timeouts, memory limits, network disabling for sandboxed code, real-time stdout/stderr streaming.

### 5.4 Analytics & Progress Tracking
*   **Requirement:** Track student engagement and success rates.
*   **Features:** Dashboards showing completion rates, average time spent on tasks, and common compilation errors.

## 6. Non-Functional Requirements
*   **Security:** strict sandboxing preventing host-system access. GDPR & SOC2 compliance.
*   **Performance:** Code execution start time < 500ms. WebSocket latency < 50ms.
*   **Scalability:** Microservices architecture to scale execution nodes independently of the core API.

## 7. Out of Scope (for MVP)
*   Video streaming and live video conferencing.
*   Mobile app native code execution.
*   Plagiarism detection AI.


---

### 📄 Source: `pricing_billing_matrix.md`
**Path:** `e:\Cores of ACE\polyglot-microservices-platform\docs\pricing_billing_matrix.md`

# Pricing & Billing Matrix

The Polyglot EdTech Platform utilizes a **B2B SaaS Hybrid Pricing Model** combining tiered subscriptions with usage-based ceilings to protect infrastructure costs.

## 1. Pricing Tiers

| Feature/Metric | Starter (Bootstrapped) | Pro (Scaling Academy) | Enterprise (University/District) |
| :--- | :--- | :--- | :--- |
| **Target Audience** | Freelance Instructors, Small Cohorts | Mid-sized Bootcamps, Coding Schools | Large Universities, Global EdTechs |
| **Base Price** | $99 / month | $499 / month | Custom Pricing (Starting $2,000/mo) |
| **Included Active Learners** | Up to 50 | Up to 500 | Unlimited |
| **Cost per Additional Learner**| $5 / learner / month | $2 / learner / month | Volume Discounted |
| **Compute Hours Included** | 500 hours / month | 5,000 hours / month | Custom / Dedicated Nodes |
| **Overage Compute Cost** | $0.05 / hour | $0.03 / hour | Negotiated |
| **White-labeling** | No (Powered by Polyglot) | Yes (Logo & Colors) | Custom Domain + Full White-label |
| **SSO Integration** | No | Google/GitHub OAuth | Enterprise SAML/SSO |
| **Support SLA** | Community / Email (48h) | Priority Email (24h) | 24/7 Dedicated Account Manager |
| **Analytics** | Basic Progress | Advanced + Exportable Reports | Custom BI Integration |

## 2. Billing Architecture (Stripe Integration)
*   **Stripe Customers:** Mapped 1:1 with `Tenants`.
*   **Subscriptions:** Handled via Stripe Subscriptions with metered usage.
*   **Usage Reporting:** The backend microservices aggregate compute hours (time spent executing code) and report to Stripe Metered Billing API daily.

## 3. Cost Control & Safeguards
To prevent abuse (e.g., cryptomining or infinite loops) and runaway infrastructure costs:
*   **Execution Timeouts:** Default 10-second timeout on all script executions.
*   **Resource Limits:** Max 256MB RAM and 0.5 vCPU per isolated container execution.
*   **Network Egress:** Blocked by default in the execution sandbox; strictly allowed only for specific external API testing lessons.
*   **Auto-Suspension:** If a tenant exceeds 200% of their compute limit without a valid payment method, execution privileges are temporarily suspended (read-only mode).


---

### 📄 Source: `user_journey_map.md`
**Path:** `e:\Cores of ACE\polyglot-microservices-platform\docs\user_journey_map.md`

# User Journey Map

This document tracks the emotional state and functional steps of a user (a student, candidate, or developer) interacting with the Polyglot Microservices Platform.

## 🗺️ User Journey Timeline

```mermaid
journey
    title Polyglot Platform: Developer Journey
    section Discovery & Onboarding
      Access Platform Dashboard: 5: User
      View available challenges/workspaces: 4: User
      Select target programming language: 4: User
    section Writing Code
      Open Web IDE (Frontend): 5: User
      Read instructions/problem statement: 4: User
      Write code with syntax highlighting: 5: User
      Input custom STDIN: 3: User
    section Execution & Feedback
      Click "Run Code": 4: User
      Platform provisions sandbox: 3: System
      Streaming execution updates via WebSocket: 5: System
      View STDOUT, STDERR, and execution time: 4: User
    section Iteration
      Analyze errors/output: 3: User
      Modify code and re-run: 4: User
      Complete challenge successfully: 5: User
```

### Emotion Scale
* **5 - Delighted**: Smooth experience (e.g., instant feedback, fast load times).
* **4 - Satisfied**: Expected behavior, clear instructions.
* **3 - Neutral/Waiting**: Brief waiting periods (sandbox provisioning, reading).
* **1-2 - Frustrated**: Only occurs if system errors or timeouts happen.

### Key Touchpoints
- **Web IDE (Frontend)**: The central hub for the user. Must feel responsive and familiar (like VS Code).
- **Interactive Terminal**: Crucial for real-time feedback. Powered by xterm.js to give a native terminal feel.
- **Run Button**: The most critical interaction. The delay between clicking "Run" and seeing the first output must be minimized (handled by pre-warmed K8s pods).


---

### 📄 Source: `user_personas.md`
**Path:** `e:\Cores of ACE\polyglot-microservices-platform\docs\user_personas.md`

# User Personas

To build a truly impactful EdTech platform, we must deeply understand the goals, frustrations, and workflows of our primary users.

---

## 1. Sarah - The Learner (Student)
**Background:** 24 years old, transitioning careers via a 12-week intensive coding bootcamp.
**Goals:**
*   Learn to code efficiently without wrestling with complex local setups (Docker, environmental variables).
*   Get immediate feedback on her code and understand compilation errors clearly.
*   Build a portfolio of working projects.

**Frustrations:**
*   Spending the first 3 days of a course just configuring her laptop.
*   Cryptic error messages that don't help her learn.
*   Losing work if her browser crashes.

**Ideal Experience:**
Logs in, clicks on the daily assignment, and is instantly presented with a dual-pane view: instructions on the left, an IDE and terminal on the right. Code runs in milliseconds.

---

## 2. Mark - The Instructor
**Background:** 35 years old, Senior Developer turned Bootcamp Lead Instructor.
**Goals:**
*   Create engaging, interactive coding exercises easily.
*   Monitor the class's progress in real-time to identify struggling students.
*   Automate the grading of assignments to focus on 1-on-1 mentoring.

**Frustrations:**
*   Downloading ZIP files of student code to test locally.
*   Students having "It works on my machine" issues.
*   Lack of visibility into *how* a student arrived at a solution (did they struggle for hours?).

**Ideal Experience:**
Creates a lesson with hidden unit tests. Opens a dashboard during class to see a matrix of green/red squares representing the live progress of all students on the current challenge.

---

## 3. Dr. Elena - The Tenant Admin (Bootcamp Director)
**Background:** 45 years old, Director of Operations for a mid-sized tech academy.
**Goals:**
*   Provide a premium, branded learning experience to justify tuition costs.
*   Manage costs (infrastructure and software licenses) predictably.
*   Ensure student data privacy compliance (GDPR, FERPA).

**Frustrations:**
*   Managing multiple fragmented tools (Zoom, Slack, Moodle, Replit) and paying separate subscriptions.
*   Vendors that offer no data isolation.

**Ideal Experience:**
Pays a predictable monthly fee. Configures the platform with the academy's logo. Can easily audit user activity and download compliance reports.

---

## 4. Alex - The Platform SuperAdmin (Internal)
**Background:** 30 years old, DevOps/Support Engineer at our SaaS company.
**Goals:**
*   Ensure platform uptime and high performance.
*   Onboard new large tenants smoothly.
*   Monitor abuse (e.g., users trying to run cryptominers in the sandboxes).

**Frustrations:**
*   Noisy neighbor problems (one tenant using all compute resources).
*   Difficulties debugging cross-tenant data leaks.

**Ideal Experience:**
Access to a global Grafana dashboard showing node health. Automated alerts for suspicious code execution patterns. One-click provisioning of new tenant environments.


---

## 🧑‍💻 Role Perspective: Backend & Systems Architect

*This section aggregates knowledge critical for the **Backend & Systems Architect** function.*

### 📄 Source: `ULTIMATE_ARCHITECTURE.md`
**Path:** `e:\Cores of ACE\polyglot-microservices-platform\ULTIMATE_ARCHITECTURE.md`

# Polyglot Microservices Platform: Ultimate Architecture Source of Truth

This document is the absolute source of truth for the platform. It maps out every component, defines the network topology, and outlines the exact execution flow of the Polyglot Microservices Platform.

---

## 📂 1. Directory Structure Flowgraph

```mermaid
flowchart LR
    ROOT["polyglot-microservices-platform/"] --> GITHUB[".github/"]
    ROOT --> COMPOSE["compose/"]
    ROOT --> DOCKER["docker/"]
    ROOT --> HELM["helm/"]
    ROOT --> K8S["k8s/"]
    ROOT --> SRC["src/"]
    ROOT --> TEST["test_e2e_gauntlet.py"]
    ROOT --> MAKEFILE["Makefile"]

    GITHUB --> WORKFLOWS[".github/workflows/"]
    WORKFLOWS --> CI["ci.yml"]

    COMPOSE --> DEVCOMP["docker-compose.dev.yml"]
    COMPOSE --> OBSCOMP["docker-compose.obs.yml"]
    COMPOSE --> PRODCOMP["docker-compose.prod.yml"]

    DOCKER --> BASE["base/"]
    DOCKER --> DEVDEV["dev/"]
    DOCKER --> GPU["gpu/"]
    DOCKER --> OBS["obs/"]
    DOCKER --> RUNTIME["runtime/"]
    RUNTIME --> CPPENGINE["Dockerfile.cpp-engine"]
    RUNTIME --> PYTHONML["Dockerfile.python-ml"]

    HELM --> AIPLATFORM["ai-platform/"]

    K8S --> REDIS["04-redis-deployment.yaml"]
    K8S --> SANDBOXPOLICY["05-sandbox-network-policy.yaml"]
    K8S --> ECLUSTER["eci-cluster-deployment.yaml"]

    SRC --> AIWORKER["ai-worker/"]
    SRC --> APIGATEWAY["api-gateway/"]
    SRC --> ENVORCH["environment-orchestrator/"]
    SRC --> CPPPROC["cpp-processing-engine/"]

    APIGATEWAY --> APISRC["src/"]
    APISRC --> EXECWS["execution_ws.py"]

    ENVORCH --> ENVSRC["src/"]
    ENVSRC --> ENVMAIN["main.py"]
    ENVSRC --> K8SMAN["k8s_manager.py"]

    CPPPROC --> CPPSRC["src/"]
    CPPSRC --> CPPMAIN["main.cpp"]
    CPPSRC --> IEXEC["IExecutionStrategy.hpp"]
    CPPSRC --> PYSTRAT["PythonStrategy.hpp"]
    CPPSRC --> CPPSTRAT["CppStrategy.hpp"]
    CPPSRC --> SECCONTAINER["SecurityContainer.hpp"]
```

---

## 🔄 2. End-to-End System Data Flow

```mermaid
sequenceDiagram
    autonumber
    participant Client as Test Script / Frontend (WebSocket Client)
    participant Gateway as API Gateway (execution_ws.py)
    participant Orch as Environment Orchestrator (main.py)
    participant K8s as K8s Cluster (k8s_manager.py)
    participant Engine as Secured Sandbox Engine (main.cpp)

    Client->>Gateway: Submit Payload (student_id, language, source_code, stdin)
    Note over Gateway: Assigns UUID, pushes job to Redis Queue.
    Gateway->>Orch: POST /api/v1/orchestrate/provision
    Note over Orch: Routes payload mapping parameters.<br/>Finds idle pre-warmed pod.
    Orch->>K8s: Dynamic API request to provision/claim pod inside 'eci-sandboxes'
    Note over K8s: Mounts lightning-fast memory-based temporary storage (`tmpfs`).
    K8s-->>Orch: Pod initialized & assigned local tracking network IP address
    Orch-->>Gateway: HTTP 200 OK (Returns target container IP)
    Gateway->>Engine: POST http://{pod_ip}:8080/api/v1/execute (Code & Stdin)
    Note over Engine: Selects target Strategy mapping contract.<br/>Forks isolated micro-runtime environment.
    Note over Engine: Child process locks down parameters (Seccomp, Rlimit, setuid).<br/>Compiles/Executes code payload.
    Engine-->>Gateway: HTTP 200 OK (Raw execution profiles: Stdout, Stderr, Exit Code)
    Gateway-->>Client: Streams status events directly to client via WebSocket
```

---

## 🏗️ 3. Microservices Breakdown

### 3.1 API Gateway (`src/api-gateway/`)
* **Role:** The entry point for all frontend users.
* **Tech Stack:** Python, FastAPI, WebSockets, Redis.
* **Mechanism:** Accepts WebSocket connection at `ws://<host>/ws/execute`. Pushes tasks to Redis `execution_queue`.

### 3.2 Environment Orchestrator (`src/environment-orchestrator/`)
* **Role:** The Kubernetes resource manager built using Clean Architecture.
* **Tech Stack:** Python, `kubernetes` client, Redis.
* **Mechanism:** 
  - Uses `k8s_provisioner_adapter.py` to claim pre-warmed pods and inject labels.
  - Uses `http_executor_adapter.py` to send code to the C++ Engine.

### 3.3 Core Processing Engine (`src/cpp-processing-engine/`)
* **Role:** Executes untrusted user code.
* **Tech Stack:** C++17, Linux Namespaces (`unshare`), Seccomp-bpf.
* **Security Container:** 
  - Restricts `prctl` limits (RAM: 512MB, CPU: 5s).
  - Applies Seccomp filters to block networking.
  - Mounts a `tmpfs` RAM disk at `/tmp` to prevent data exfiltration.

---

## 🔧 4. How to Add a New Language

Because of the **Strategy Design Pattern**, adding a new language does not require touching the Python routing code. 

**Step 1: Install the Runtime in Docker**
Update `docker/runtime/Dockerfile.cpp-engine` by adding an `apt-get install` command for the new language (e.g., `default-jdk` for Java).

**Step 2: Create the Language Strategy (C++)**
Create a file like `JavaStrategy.hpp` inheriting from `BaseStrategy`. You only need to implement 3 methods:
1. `get_source_file_path()`
2. `get_compile_command()`
3. `get_execute_command()`

**Step 3: Register Strategy in Orchestrator**
Update `SandboxOrchestrator.hpp` to instantiate your strategy if the language string matches (e.g., `if (language == "java") ...`).

**Step 4: Update K8s Routing**
In `src/environment-orchestrator/src/k8s_manager.py`, update `env_mapping` for your language. In `k8s/08-prewarmed-engines.yaml`, duplicate a pod deployment block for your new engine type (e.g., `prewarmed-java-engine`).

---

## 🚨 5. Common Debugging & The "Walled Garden"

If microservices cannot communicate:

1. **Host vs K8s Mismatch:** Windows host cannot route to K8s internal IPs (`10.244.x.x`). 
   - *Fix:* Ensure all services (Gateway, Orchestrator) run *inside* the K8s cluster or use `kubectl port-forward` during local dev.
2. **Localhost resolution:** Inside Docker, `localhost` refers to the container itself, not the host machine or sibling containers. 
   - *Fix:* Address sibling containers using Kubernetes Service Names (e.g., `redis-svc`).
3. **Silent Crash (Exit Code 1):** The C++ sandbox crashed before executing the script.
   - *Fix:* Check `strerror(errno)` in the child process. Often caused by an invalid binary path (e.g., `/usr/local/bin/python3` instead of `/usr/bin/python3`).

---

## 🐳 6. Critical Cheat Sheet (Docker / K8s)

- **View Cluster Pods:** `kubectl get pods -A`
- **View Live Pod Logs:** `kubectl logs -f <pod_name>`
- **Enter Pod Shell:** `kubectl exec -it <pod_name> -- bash`
- **Apply Manifests:** `kubectl apply -f k8s/`
- **Restart Deployment:** `kubectl rollout restart deployment <name>`
- **Delete Sandbox Namespace (Hard Reset):** `kubectl delete namespace eci-sandboxes`


---

### 📄 Source: `api_contracts.md`
**Path:** `e:\Cores of ACE\polyglot-microservices-platform\docs\api_contracts.md`

# API Contracts

## Overview
This document outlines the REST and WebSocket endpoints for the Polyglot Microservices Platform.
The APIs are built using **FastAPI** with async execution and WebSockets for real-time sandbox execution feedback.

## Base URL
`/api/v1`

## Authentication & Authorization
- **Headers:** `Authorization: Bearer <JWT_TOKEN>`
- **Multi-Tenancy:** The `X-Tenant-ID` header is required for operations if not derived from the JWT claims.

---

## REST Endpoints

### Tenants

#### `POST /tenants`
Create a new tenant.
- **Request Body:** `{"name": "string", "parent_id": "uuidv7 (optional)"}`
- **Response:** `201 Created` - `{"id": "uuidv7", "name": "string", "path": "ltree"}`

#### `GET /tenants/{tenant_id}`
Get tenant details.
- **Response:** `200 OK` - `{"id": "uuidv7", "name": "string", "path": "ltree"}`

---

### Users

#### `POST /users`
Register a new user within a tenant.
- **Request Body:** `{"email": "string", "password": "string", "role": "string"}`
- **Response:** `201 Created` - `{"id": "uuidv7", "email": "string", "role": "string"}`

#### `GET /users/me`
Get current user details.
- **Response:** `200 OK` - `{"id": "uuidv7", "tenant_id": "uuidv7", "email": "string", "role": "string"}`

---

### Courses

#### `GET /courses`
List all courses for the current tenant.
- **Response:** `200 OK` - `[{"id": "uuidv7", "title": "string", "description": "string"}]`

#### `POST /courses`
Create a new course.
- **Request Body:** `{"title": "string", "description": "string"}`
- **Response:** `201 Created` - `{"id": "uuidv7", "title": "string", "description": "string"}`

#### `GET /courses/{course_id}/modules`
Get the hierarchical module structure for a course.
- **Response:** `200 OK` - `[{"id": "uuidv7", "module_path": "string", "title": "string"}]`

---

### Submissions

#### `GET /submissions`
List user's past submissions.
- **Response:** `200 OK` - `[{"id": "uuidv7", "course_module_id": "uuidv7", "language": "string", "status": "string", "created_at": "timestamp"}]`

#### `POST /submissions`
Submit code for asynchronous execution (alternative to WebSocket).
- **Request Body:** `{"course_module_id": "uuidv7", "language": "string", "code": "string"}`
- **Response:** `202 Accepted` - `{"submission_id": "uuidv7", "status": "PENDING"}`

#### `GET /submissions/{submission_id}`
Poll the status and result of a specific submission.
- **Response:** `200 OK` - `{"id": "uuidv7", "status": "COMPLETED", "result": {"stdout": "...", "stderr": "", "exit_code": 0}}`

---

## WebSocket Endpoints

### Sandbox Code Execution

#### `WS /ws/execute`
Establishes a bi-directional real-time connection for code execution. This interfaces with the C++/WASM Sandbox engine for safe execution.

**Connection Initialization:**
Client must pass JWT token either via query parameters `?token=<JWT>` or in the first initialization message.

**Client to Server Messages:**
```json
{
  "type": "EXECUTE",
  "payload": {
    "course_module_id": "uuidv7",
    "language": "python",
    "code": "print('Hello World')",
    "input": "optional stdin inputs"
  }
}
```

**Server to Client Messages:**
The server sends events as the execution progresses in the sandbox.

1. **Status Update (Acknowledged):**
```json
{
  "type": "STATUS",
  "payload": {
    "submission_id": "uuidv7",
    "status": "RUNNING"
  }
}
```

2. **Stream Output (Real-time stdout/stderr):**
```json
{
  "type": "STREAM",
  "payload": {
    "submission_id": "uuidv7",
    "stream": "stdout",
    "chunk": "Hello World\n"
  }
}
```

3. **Execution Result (Completed):**
```json
{
  "type": "RESULT",
  "payload": {
    "submission_id": "uuidv7",
    "status": "COMPLETED",
    "exit_code": 0,
    "execution_time_ms": 42
  }
}
```

4. **Error:**
```json
{
  "type": "ERROR",
  "payload": {
    "message": "Compilation failed or Runtime Error",
    "details": "..."
  }
}
```


---

### 📄 Source: `api_sequence_diagram.md`
**Path:** `e:\Cores of ACE\polyglot-microservices-platform\docs\api_sequence_diagram.md`

# API Sequence Diagram: Code Execution WebSocket Flow

This document outlines the step-by-step visual timeline for code execution processes occurring over WebSocket connections. It highlights the interactions between the client, API gateway, task queue, execution workers, and the C++ sandbox engine.

```mermaid
sequenceDiagram
    autonumber
    actor Client as Candidate Client
    participant API as FastAPI WS Gateway
    participant Redis as Redis Pub/Sub & Queue
    participant Worker as Execution Worker
    participant Sandbox as C++ Sandbox Engine
    participant DB as PostgreSQL DB

    Note over Client, DB: Connection & Authentication
    Client->>API: 1. Connect WebSocket (Auth Token, Exam ID)
    API->>DB: 2. Validate Token & Exam Status
    DB-->>API: 3. Validation Success
    API-->>Client: 4. Connection Established (ACK)

    Note over Client, DB: Code Execution Flow
    Client->>API: 5. Send Code Execution Request (Language, Source Code, Inputs)
    API->>API: 6. Sanitize Input & Check Rate Limits
    API->>Redis: 7. Enqueue Execution Task
    API-->>Client: 8. Acknowledge Receipt (Task ID = Pending)

    Redis->>Worker: 9. Pop Execution Task
    Worker->>Sandbox: 10. Provision Isolated Sandbox (cgroups, namespaces)
    Worker->>Sandbox: 11. Inject Code & Standard Input
    
    activate Sandbox
    Sandbox->>Sandbox: 12. Compile Code (if applicable)
    Sandbox->>Sandbox: 13. Execute Code (Enforce CPU/Memory/Time Limits)
    Sandbox-->>Worker: 14. Return Output (stdout/stderr) & Resource Usage
    deactivate Sandbox

    Worker->>DB: 15. Persist Execution Results (Logs, Status, Metrics)
    Worker->>Redis: 16. Publish Result Event (Task ID, Payload)
    Redis->>API: 17. Subscribe to Result Event
    API-->>Client: 18. Send Execution Result (WebSocket Message)
    
    Note over Client, DB: Disconnection
    Client->>API: 19. Disconnect WebSocket
    API->>DB: 20. Update Session Status
    API-->>Client: 21. Connection Closed
```

## Description of Components

1. **Candidate Client**: The frontend interface where the user writes and submits code.
2. **FastAPI WS Gateway**: The WebSocket server handling real-time, bi-directional communication, authentication, and payload validation.
3. **Redis Pub/Sub & Queue**: Acts as the message broker between the API Gateway and the Execution Workers, ensuring scalability and decoupling.
4. **Execution Worker**: A background service that orchestrates the execution of code tasks.
5. **C++ Sandbox Engine**: A highly secure, isolated environment (utilizing technologies like Linux namespaces, seccomp, and cgroups) to safely compile and run untrusted code.
6. **PostgreSQL DB**: The persistent storage layer maintaining state, execution logs, and analytics.


---

### 📄 Source: `database_schema_erd.md`
**Path:** `e:\Cores of ACE\polyglot-microservices-platform\docs\database_schema_erd.md`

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


---

### 📄 Source: `data_dictionary.md`
**Path:** `e:\Cores of ACE\polyglot-microservices-platform\docs\data_dictionary.md`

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


---

### 📄 Source: `frontend_component_architecture.md`
**Path:** `e:\Cores of ACE\polyglot-microservices-platform\docs\frontend_component_architecture.md`

# Frontend Component Architecture

## 1. Overview
The Polyglot Microservices Platform frontend provides a rich, interactive, and responsive user interface for the Classroom Dashboard and code execution environments. It is built with **React** and **Vite**, prioritizing speed, modularity, and developer experience. 

A key differentiator of this architecture is the **hybrid execution model**: it combines **client-side WebAssembly (WASM)** for high-performance, secure local execution of languages like C/C++/Rust, with **server-side WebSocket-based execution** for languages like Python and Java. Both execution models are seamlessly abstracted behind a unified `xterm.js` terminal interface.

---

## 2. Technology Stack
* **Framework:** React 18+ (Functional Components, Hooks)
* **Build Tool:** Vite (Lightning-fast HMR, optimized production builds)
* **Language:** TypeScript (Type safety, superior IDE support, predictable refactoring)
* **Styling:** Tailwind CSS (Utility-first styling, rapid UI development)
* **State Management:** Zustand (Lightweight, unopinionated global state)
* **Code Editor:** Monaco Editor (VS Code's core editor, rich syntax highlighting, autocomplete)
* **Terminal:** xterm.js (Full-featured terminal emulation for interactive I/O)
* **WASM Integration:** Emscripten / Web Workers (Non-blocking client-side execution)

---

## 3. Directory Structure
The project follows a feature-based structure to ensure scalability as the platform grows.

```text
src/
 ┣ assets/              # Static assets (images, fonts, global CSS)
 ┣ components/          # Reusable UI components
 ┃ ┣ common/            # Buttons, Modals, Loaders, Layout components
 ┃ ┣ dashboard/         # Classroom Dashboard specific components (CourseCards, Activity)
 ┃ ┣ editor/            # Monaco Editor wrappers
 ┃ ┗ terminal/          # xterm.js integration component
 ┣ features/            # Feature-based modules
 ┃ ┣ auth/              # Authentication logic & components
 ┃ ┣ classroom/         # Classroom & Assignment logic
 ┃ ┗ workspace/         # IDE workspace management
 ┣ hooks/               # Custom React hooks (e.g., useWasm, useWebSocket)
 ┣ layouts/             # Page layouts (e.g., MainLayout, WorkspaceLayout)
 ┣ pages/               # Route components (Dashboard, IDE, Settings)
 ┣ services/            # External integrations
 ┃ ┣ api/               # REST API clients (Axios/Fetch wrappers)
 ┃ ┣ ws/                # WebSocket connection management
 ┃ ┗ wasm/              # Web Worker wrappers for WASM execution
 ┣ store/               # Zustand stores
 ┣ styles/              # Global styles, Tailwind configuration
 ┣ utils/               # Helper functions
 ┗ App.tsx              # Root component and Routing
```

---

## 4. Core Components Architecture

### 4.1. Classroom Dashboard (`pages/Dashboard`)
The landing area for students and instructors, providing an overview of courses, assignments, and analytics.
* **Component Breakdown:**
  * `<DashboardLayout>`: Main wrapper containing sidebar navigation and a top app bar.
  * `<CourseGrid>`: Displays a grid of `<CourseCard>` components for enrolled courses.
  * `<AssignmentTable>`: A sortable/filterable data table showing pending, completed, and upcoming assignments with status indicators.
  * `<ProgressTracker>`: Visual representations (charts/bars) of student progress.

### 4.2. Workspace / IDE (`pages/Workspace`)
The primary interface for writing, testing, and executing code.
* **Layout:** Resizable split panes managing the Sidebar, Editor, and Terminal.
* **Component Breakdown:**
  * `<FileExplorer>`: Tree view managing virtual (WASM filesystem) or remote files.
  * `<EditorContainer>`: A React wrapper around `@monaco-editor/react`. Handles language-specific syntax highlighting, themes, and captures the current code buffer for execution.
  * `<InteractiveTerminal>`: A React wrapper around `xterm.js`. Handles raw user input (stdin) and displays stdout/stderr using standard ANSI escape codes for coloring and formatting.

---

## 5. Interactive Execution & I/O Handling

The `<InteractiveTerminal>` is the bridge between the user and the execution engine. It uses `xterm-addon-fit` for responsive resizing and `xterm-addon-webgl` for rendering performance.

### 5.1. Hybrid Execution Strategy
When the user clicks "Run", the frontend determines the execution target based on the selected language:

#### A. Client-Side WASM (C / C++ / Rust)
To ensure the main React UI thread remains responsive (especially during infinite loops or heavy computation), WASM execution is offloaded.
1. **Web Workers:** The compiled WASM module is loaded and executed inside a dedicated Web Worker (`services/wasm/wasmWorker.ts`).
2. **I/O Redirection:**
   * **Stdout:** Standard output from the WASM runtime (e.g., `printf`) is captured and sent via `postMessage` to the main thread, which directly calls `xterm.write()`.
   * **Stdin:** When the WASM module blocks for input (e.g., `scanf`), it halts execution and requests input. Using `SharedArrayBuffer` and `Atomics.wait()`, the worker pauses synchronously while the main thread captures the user's input from `xterm.js` and writes it to the shared buffer, allowing the worker to resume.

#### B. Server-Side Execution (Python / Java / Go)
For languages executed securely in the backend Kubernetes sandboxes:
1. **WebSocket Connection:** The frontend establishes a persistent connection to the API Gateway (`ws://<host>/ws/execute`).
2. **Initialization:** The source code and execution parameters are sent as an initial JSON payload.
3. **I/O Streaming:**
   * **Stdout/Stderr:** The Gateway pushes real-time execution logs from the backend PTY (pseudo-terminal). The frontend routes these directly to `xterm.write()`.
   * **Stdin:** User keystrokes in `xterm.js` are captured via `xterm.onData` and sent immediately over the WebSocket as structured messages (`{ "type": "stdin", "data": "..." }`) to be injected into the remote process.

---

## 6. State Management

Using **Zustand** ensures a scalable, boilerplate-free approach to managing cross-component state.
* `useAuthStore`: Manages JWT tokens, user identity, and RBAC roles (Student/Instructor/Admin).
* `useWorkspaceStore`: Tracks the active file, selected programming language, editor theme, and layout pane sizes.
* `useTerminalStore`: Manages the execution context. Tracks whether the terminal is `Connected`, `Disconnected`, or `Executing`, buffers output history for pane resizing, and holds references to active WebSockets or Web Workers for lifecycle management (e.g., killing a runaway process).

---

## 7. Complete Interaction Flow

1. **Write Code:** The user selects a language (e.g., "Python") and writes code in `<EditorContainer>`.
2. **Trigger Execution:** The user clicks "Run".
3. **Routing:** The `<Workspace>` checks `useWorkspaceStore` for the active language.
4. **If Server-Side (Python):**
   * `ExecutionManager` connects to the API Gateway WebSocket.
   * `<InteractiveTerminal>` attaches its input listener to the WebSocket sender.
   * Code is transmitted, and execution begins in the K8s sandbox.
5. **If Client-Side (C++ WASM):**
   * `WasmManager` spawns or reuses a Web Worker.
   * The WASM binary is loaded into the worker.
   * `<InteractiveTerminal>` attaches its input listener to the Web Worker's stdin bridge.
   * Execution runs securely and instantly in the browser.
6. **Teardown:** Upon execution completion (or if the user clicks "Stop"), connections are closed, workers are terminated, and the `useTerminalStore` resets the state to `Idle`.


---

### 📄 Source: `gateway_architecture_notes.md`
**Path:** `e:\Cores of ACE\polyglot-microservices-platform\docs\gateway_architecture_notes.md`

# The Gateway Layer: Reverse Proxy, Load Balancer, and API Gateway

This document explores the infrastructure components that sit between a user and a backend server to ensure scalability, reliability, and security.

## 1. The Single Server Bottleneck
- A direct connection between a client and a single server works for small traffic but fails under load.
- Exposed servers handle too many responsibilities (SSL/TLS, application logic, static files, and security), leading to performance degradation.

## 2. Reverse Proxy
- **Definition:** A component that sits in front of backend servers and works on their behalf.
- **Key Benefits:**
    - **SSL Termination:** Offloads expensive TLS handshakes from the application server.
    - **Caching:** Serves repetitive responses (e.g., product catalogs) from memory, bypassing the backend.
    - **Compression:** Reduces payload size using *Gzip* or *Brotli*.
    - **Security:** Hides server IP addresses and blocks malicious traffic.

## 3. Load Balancer
- **Problem:** A single backend server reaches capacity; adding multiple servers requires a way to distribute traffic.
- **Strategies:**
    - **Round Robin:** Sequential distribution.
    - **Least Connections:** Sends traffic to the server with the fewest active requests.
    - **IP Hashing:** Routes specific client IPs to the same backend for session consistency.
- **Layer 4 vs. Layer 7:**
    - **Layer 4:** Operates on TCP/IP; fast but unaware of HTTP content.
    - **Layer 7:** Inspects URLs, headers, and cookies; allows intelligent content-based routing.
- **Health Checks:** Automatically removes failing servers from the traffic pool to ensure high availability.

## 4. API Gateway
- **Context:** Essential for microservices architectures to avoid duplicated infrastructure code across multiple services.
- **Core Functions:**
    - **Authentication/Authorization:** Validates tokens and permissions at the edge.
    - **Rate Limiting:** Protects the system from abuse/spikes.
    - **Request/Response Transformation:** Translates between formats (e.g., JSON to XML).
    - **API Versioning:** Routes requests to specific versions of a service.
    - **Visibility:** Centralized logging and monitoring for the entire system.

## 5. Modern Architecture & Decision Framework
- **Why they are confused:** Modern tools (like *Nginx*, *Kong*, and *Envoy*) often combine all three roles depending on configuration.
- **Real-world layering:**
    - **CDN:** Globally distributed edge servers for static content.
    - **API Gateway:** Entry point for authentication and policy enforcement.
    - **Load Balancer:** Distributes traffic to specific service clusters.
    - **Reverse Proxy:** Internal proxying for service-to-service communication.

**Key Takeaway:** These components are not competitors but complementary layers that solve distinct problems as systems scale from a simple monolith to complex, distributed microservices.


---

### 📄 Source: `multi_tenancy_architecture.md`
**Path:** `e:\Cores of ACE\polyglot-microservices-platform\docs\multi_tenancy_architecture.md`

# Multi-Tenancy Architecture Strategy

## Overview
This document outlines the multi-tenancy strategy for the EdTech SaaS platform, specifically how tenant data (Universities and Organizations) is isolated, managed, and secured.

## 1. Tenancy Model
We are adopting a **Logical Isolation (Shared Database, Shared Schema)** approach, implemented via **Row-Level Security (RLS)** in PostgreSQL. 

### Why Logical Isolation?
- **Scalability**: Can handle thousands of university tenants without the overhead of provisioning thousands of database schemas or instances.
- **Maintainability**: Schema migrations are applied once across the entire database.
- **Cost-Efficiency**: Maximizes resource utilization of the database tier.

## 2. Tenant Identification
- Every tenant (University/Organization) is assigned a globally unique `tenant_id` using **UUIDv7** (time-ordered, DB index friendly).
- Every tenant-scoped table MUST include a `tenant_id` column.
- The `tenant_id` must be part of the primary key or a composite index to ensure optimal query performance.

## 3. Data Isolation Enforcement
### PostgreSQL Row-Level Security (RLS)
- RLS policies will be strictly enforced at the database level.
- The application layer (microservices) will set a session variable (e.g., `SET app.current_tenant_id = '...'`) at the start of every transaction based on the authenticated context.
- Database policies will ensure queries automatically filter by the current session's `tenant_id`.
  
### Application-Layer Guardrails
- Object Relational Mappers (ORMs) / Query Builders must have global scopes/filters applied by default to inject the `tenant_id` into all `WHERE` clauses as a defense-in-depth measure.

## 4. Cross-Tenant Data & Shared Resources
- Global configuration and shared resources (e.g., standard curricula, global taxonomies) will reside in tenant-agnostic tables (lacking a `tenant_id` or having a specific `is_global` flag).
- Tenant-specific overrides of global templates will be supported via a shadowing pattern.

## 5. Storage and Media Isolation
- Cloud Storage (e.g., AWS S3, Google Cloud Storage) will use a hierarchical folder structure: `/tenants/{tenant_id}/...`
- IAM policies or pre-signed URLs will enforce access control to ensure a user can only access blobs belonging to their `tenant_id`.

## 6. Backup & Compliance
- Regular full-database backups will be maintained.
- For tenants requiring strict compliance (e.g., data residency, physical isolation), an enterprise tier will offer a **Database-per-Tenant** or **Dedicated Cluster** deployment model. The application architecture must remain flexible enough to route connections to tenant-specific databases when configured.


---

### 📄 Source: `state_machine_diagram.md`
**Path:** `e:\Cores of ACE\polyglot-microservices-platform\docs\state_machine_diagram.md`

# State Machine Diagram: Exam Lifecycle

This diagram maps the lifecycles and state transitions of an examination, moving from the setup phase (Pre-Exam) to active assessment (Active Exam) and finally to grading and review (Post-Exam).

```mermaid
stateDiagram-v2
    [*] --> Pre_Exam : Create Exam

    state Pre_Exam {
        [*] --> Draft
        Draft --> Configuration : Add Questions & Constraints
        Configuration --> Published : Finalize Details
        Published --> Scheduled : Set Start/End Times
    }

    Pre_Exam --> Active_Exam : Candidate Begins / Start Time Reached

    state Active_Exam {
        [*] --> In_Progress
        In_Progress --> Paused : Admin/Proctor Intervention
        Paused --> In_Progress : Admin/Proctor Resumes
        In_Progress --> Disconnected : Network/Client Issue
        Disconnected --> In_Progress : Client Reconnects within Grace Period
        Disconnected --> Terminated : Grace Period Expires
    }

    Active_Exam --> Post_Exam : Candidate Submits / Time Expires / Terminated

    state Post_Exam {
        [*] --> Awaiting_Grading
        Awaiting_Grading --> Auto_Grading : System evaluates Code & MCQs
        Auto_Grading --> Manual_Review : Requires Instructor Feedback
        Auto_Grading --> Graded : No manual review needed
        Manual_Review --> Graded : Instructor completes review
        Graded --> Results_Published : Admin Approves Release
    }

    Post_Exam --> [*] : Archival
```

## Lifecycle Phases

1. **Pre-Exam (Setup)**:
   - **Draft**: Initial creation state.
   - **Configuration**: Defining parameters, allowed languages, and coding questions.
   - **Published/Scheduled**: Exam is ready to be taken but waiting for the designated start time.

2. **Active Exam (Execution)**:
   - **In Progress**: Candidate is actively interacting with the WebSocket and submitting code.
   - **Paused/Disconnected**: Temporary halt states for handling technical issues or proctor interventions.
   - **Terminated**: Forced end due to violations or timeouts.

3. **Post-Exam (Grading)**:
   - **Awaiting Grading**: Submissions are queued for evaluation.
   - **Auto Grading**: Backend services automatically check code against hidden test cases.
   - **Manual Review**: Instructors review subjective or partially correct code submissions.
   - **Results Published**: Final scores are available to the candidate.


---

### 📄 Source: `user_flow_diagram.md`
**Path:** `e:\Cores of ACE\polyglot-microservices-platform\docs\user_flow_diagram.md`

# User Flow Diagram

This document maps out the logical flowchart of user interactions and system responses within the Polyglot Microservices Platform frontend.

## 🔀 Frontend Interaction Flow

```mermaid
flowchart TD
    A[User Lands on Dashboard] --> B{Is Authenticated?}
    B -- No --> C[Login / Sign Up Page]
    C --> A
    B -- Yes --> D[Select Workspace / Language]
    
    D --> E[Open Main IDE View]
    E --> F[Code Editor Pane]
    E --> G[Standard Input Pane]
    E --> H[Interactive Terminal / Output Pane]
    
    F --> I[Type/Edit Code]
    I --> J{Ready to Run?}
    J -- No --> I
    
    G --> K[Enter Custom STDIN (Optional)]
    K --> J
    
    J -- Yes --> L((Click "Run"))
    L --> M[Frontend Opens WebSocket Connection]
    
    M --> N[Display "Provisioning Sandbox..." in Terminal]
    N --> O{Execution Status Updates}
    
    O -- "Code Running" --> P[Stream STDOUT/STDERR to Terminal]
    P --> Q[Execution Completes]
    Q --> R[Display Exit Code and Execution Time]
    
    O -- "Error" --> S[Display Error Message (e.g., Timeout, OOM)]
    S --> T[Suggest Fixes / Highlight Lines]
    
    R --> U{Analyze Results}
    U -- Needs Fix --> I
    U -- Success --> V[Submit / Save Workspace]
```

### Detailed Flow Descriptions
- **Dashboard Selection:** Users choose their preferred programming language (Python, C++, Java, etc.), which dictates the syntax highlighting and execution engine parameters.
- **WebSocket Connection:** When the user clicks "Run", the UI prevents multiple submissions and establishes a WebSocket connection to `ws://<api-gateway>/ws/execute`.
- **Streaming Output:** The frontend leverages `xterm.js` to parse incoming ANSI escape codes and raw text over the WebSocket, rendering it incrementally so the user doesn't have to wait for the entire process to finish before seeing output.


---

### 📄 Source: `DB_schema.md`
**Path:** `e:\Cores of ACE\polyglot-microservices-platform\Polyglot_Doc\Document\DB\DB_schema.md`

# Polyglot Database Schema (PostgreSQL)

*Designed by: AI Data Remediation Engineer & Backend Architect*

## 1. Organizations (Multi-tenant root)
```sql
CREATE TABLE organizations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name TEXT NOT NULL,
    type TEXT NOT NULL CHECK (type IN ('university', 'bootcamp', 'enterprise')),
    subscription_tier TEXT DEFAULT 'free',
    compute_budget_usd DECIMAL(10,2) DEFAULT 0.00,
    created_at TIMESTAMPTZ DEFAULT NOW()
);
```

## 2. Users & RBAC
```sql
CREATE TABLE users (
    id UUID PRIMARY KEY,
    organization_id UUID REFERENCES organizations(id),
    email TEXT UNIQUE NOT NULL,
    role TEXT NOT NULL CHECK (role IN ('super_admin', 'uni_admin', 'faculty', 'student')),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMPTZ DEFAULT NOW()
);
```

## 3. Curriculum Policies (Teacher Governance)
```sql
CREATE TABLE curriculum_policies (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    course_id TEXT NOT NULL,
    faculty_id UUID REFERENCES users(id),
    max_ram_mb INTEGER DEFAULT 128,
    max_cpu_time_sec INTEGER DEFAULT 5,
    allow_network BOOLEAN DEFAULT FALSE,
    allowed_languages JSONB DEFAULT '["cpp", "python", "java"]',
    force_wasm BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMPTZ DEFAULT NOW()
);
```

## 4. Execution Telemetry (AI Data Remediation Source)
```sql
CREATE TABLE execution_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    student_id UUID REFERENCES users(id),
    policy_id UUID REFERENCES curriculum_policies(id),
    execution_route TEXT CHECK (execution_route IN ('WASM', 'K8S')),
    exit_code INTEGER,
    memory_used_mb DECIMAL(10,2),
    execution_time_ms INTEGER,
    anomaly_flag BOOLEAN DEFAULT FALSE, -- Flagged by Data Remediation SLM
    created_at TIMESTAMPTZ DEFAULT NOW()
);
```

### Note on AI Data Remediation
The `execution_logs` table scales massively (millions of rows daily). The AI Data Remediation Engineer utilizes an air-gapped SLM (Phi-3) to read rows where `anomaly_flag = TRUE` (e.g., impossible memory usage spikes). 
The pipeline uses `sentence-transformers` to cluster anomalous error outputs, allowing the SLM to generate a single deterministic Python lambda to clean the dataset before pushing it to the Silver Lakehouse layer for Faculty BI Dashboards.


---

## 🧑‍💻 Role Perspective: DevOps & Infrastructure Engineer

*This section aggregates knowledge critical for the **DevOps & Infrastructure Engineer** function.*

### 📄 Source: `docker_k8s_cmds.md`
**Path:** `e:\Cores of ACE\polyglot-microservices-platform\docker_k8s_cmds.md`

# 🐳 Docker Important Commands

## 🔹 Running containers দেখতে

```bash id="g2b9bh"
docker ps
```

সব running container দেখাবে।

---

## 🔹 সব container দেখতে (stopped সহ)

```bash id="zkv6x4"
docker ps -a
```

---

## 🔹 Docker images দেখতে

```bash id="c9m1q0"
docker images
```

---

## 🔹 Container logs দেখতে

```bash id="owf5ht"
docker logs <container_id>
```

Live logs:

```bash id="f9m1f6"
docker logs -f <container_id>
```

---

## 🔹 Container এর ভিতরে ঢুকতে

```bash id="6ylz3w"
docker exec -it <container_id> bash
```

Alpine হলে:

```bash id="7m0kh7"
docker exec -it <container_id> sh
```

---

## 🔹 Container stop/start/restart

Stop:

```bash id="f2f1dz"
docker stop <container_id>
```

Start:

```bash id="5q4xow"
docker start <container_id>
```

Restart:

```bash id="4f1g5j"
docker restart <container_id>
```

---

## 🔹 Container delete

```bash id="qq5f53"
docker rm <container_id>
```

Force delete:

```bash id="jlwm0f"
docker rm -f <container_id>
```

---

## 🔹 Image delete

```bash id="i6ldqj"
docker rmi <image_id>
```

---

## 🔹 Build Docker image

```bash id="uxkq17"
docker build -t myapp .
```

---

## 🔹 Run container

```bash id="7y0fsk"
docker run -p 8080:8080 myapp
```

Detached mode:

```bash id="g3nuh1"
docker run -d -p 8080:8080 myapp
```

---

# ☸️ Kubernetes (`kubectl`) Important Commands

---

# 🔹 Cluster info

```bash id="6d3j2v"
kubectl cluster-info
```

---

# 🔹 Nodes দেখতে

```bash id="th44eo"
kubectl get nodes
```

Detailed:

```bash id="lm2c6u"
kubectl get nodes -o wide
```

---

# 🔹 Pods দেখতে

```bash id="5isf87"
kubectl get pods
```

সব namespace সহ:

```bash id="m9w2be"
kubectl get pods -A
```

Detailed:

```bash id="v3k6j4"
kubectl get pods -o wide
```

Live watch:

```bash id="z5o0f1"
kubectl get pods -w
```

---

# 🔹 Pod details

```bash id="fw1q8v"
kubectl describe pod <pod_name>
```

---

# 🔹 Pod logs

```bash id="sl5t2m"
kubectl logs <pod_name>
```

Live:

```bash id="fxh9m4"
kubectl logs -f <pod_name>
```

---

# 🔹 Pod এর ভিতরে ঢুকতে

```bash id="h0h9yh"
kubectl exec -it <pod_name> -- bash
```

Alpine:

```bash id="h3md7l"
kubectl exec -it <pod_name> -- sh
```

---

# 🔹 Deployment দেখতে

```bash id="v4gl47"
kubectl get deployments
```

---

# 🔹 Services দেখতে

```bash id="fw3h6r"
kubectl get svc
```

---

# 🔹 YAML apply করা

```bash id="8pj6uh"
kubectl apply -f deployment.yaml
```

Folder:

```bash id="x7e3jj"
kubectl apply -f k8s/
```

---

# 🔹 Resource delete করা

```bash id="k7x4ij"
kubectl delete -f deployment.yaml
```

বা:

```bash id="l7r8y1"
kubectl delete pod <pod_name>
```

---

# 🔹 Deployment restart

```bash id="w6m2yt"
kubectl rollout restart deployment <deployment_name>
```

---

# 🔹 Deployment status

```bash id="0p5k4v"
kubectl rollout status deployment <deployment_name>
```

---

# 🔹 Scale pods

```bash id="y4v2nm"
kubectl scale deployment myapp --replicas=3
```

---

# 🔹 Current context দেখতে

```bash id="vg7m2o"
kubectl config current-context
```

সব context:

```bash id="fz5q9n"
kubectl config get-contexts
```

Switch:

```bash id="g2s8xq"
kubectl config use-context <context_name>
```

---

# 🔹 Namespace commands

সব namespace:

```bash id="q2z7u9"
kubectl get ns
```

Specific namespace:

```bash id="j4m0eg"
kubectl get pods -n default
```

---

# 🔥 Extremely Useful Debug Commands

## Events দেখতে

```bash id="v1s4iw"
kubectl get events
```

---

## Resource usage

```bash id="g8u7q0"
kubectl top pods
```

```bash id="v9w5m3"
kubectl top nodes
```

---

# 🚀 Most Used Workflow

## Docker

```bash id="u2d8jg"
docker build -t myapp .
docker run -d -p 8080:8080 myapp
docker ps
docker logs -f <id>
```

---

## Kubernetes

```bash id="x4f2pu"
kubectl apply -f k8s/
kubectl get pods
kubectl logs -f <pod>
kubectl describe pod <pod>
kubectl get svc
```


---

### 📄 Source: `ci_cd_pipeline_spec.md`
**Path:** `e:\Cores of ACE\polyglot-microservices-platform\docs\ci_cd_pipeline_spec.md`

# CI/CD Pipeline Specification

## Overview
This document outlines the Continuous Integration and Continuous Deployment (CI/CD) pipelines for the Polyglot Microservices Platform. Our strategy leverages GitHub Actions to automate testing, building, and deploying the platform across our environments (Staging and Production). 

## Environments
1. **Staging**: `staging.polyglot-platform.internal`
   - Trigger: Commits and PR merges to the `main` branch.
   - Purpose: Integration testing, UAT, and verifying Helm chart deployments.
2. **Production**: `app.polyglot-platform.com`
   - Trigger: GitHub Releases (Semantic Version tags e.g., `v1.2.0`).
   - Purpose: Live student and instructor traffic.

## Pipeline Architecture

The pipeline consists of three main workflows:
1. **Continuous Integration (PR Checks)**
2. **Staging Deployment (Continuous Delivery)**
3. **Production Deployment (Manual / Tagged Release)**

### 1. Continuous Integration (CI) Workflow
**Trigger**: `pull_request` against `main`
**Jobs**:
- **Lint & Format**: Runs standard linters (ESLint, Flake8/Black, clang-format).
- **Unit Testing**: Runs Pytest (Backend), Jest (Frontend), and Catch2/GTest (C++ Engine).
- **Security Scan**: 
  - SonarQube for static application security testing (SAST).
  - Trivy for container vulnerability scanning (for base Docker images).
- **Build Verification**: Builds Docker images locally to ensure no build-time errors.

### 2. Staging Deployment Workflow
**Trigger**: `push` to `main`
**Jobs**:
- **Build & Push**: Builds the Frontend, FastAPI Backend, and Sandbox Worker images, pushing them to GitHub Container Registry (ghcr.io) tagged with the commit SHA (`sha-<hash>`).
- **Helm Chart Update**: Packages the Helm charts and pushes them to our internal chart repository.
- **Deploy to Staging**:
  - Authenticates with the Staging Kubernetes Cluster via OIDC.
  - Runs `helm upgrade --install` with the new image tags and Staging `values.yaml`.
- **E2E Testing**: Runs Playwright or Cypress tests against the Staging environment.

### 3. Production Deployment Workflow
**Trigger**: `release` created (published)
**Jobs**:
- **Build & Push**: Builds and pushes Docker images tagged with the Release tag (e.g., `v1.2.0`) to GHCR.
- **Deploy to Production**: 
  - Requires manual approval from the Infrastructure & Security Squad.
  - Authenticates with Production K8s Cluster.
  - Runs `helm upgrade --install` using Production `values.yaml` (which includes stricter ResourceQuotas and higher replica counts).
- **Smoke Tests**: Runs minimal critical path tests to ensure the platform is healthy.

## Observability & Rollbacks
- **Prometheus/Grafana Annotations**: Every deployment adds an annotation to Grafana so we can correlate metrics spikes (e.g., student submission bursts) with recent releases.
- **Rollback Strategy**: If post-deployment smoke tests fail or if Prometheus alert rules fire (e.g., High 5xx error rates) within 5 minutes of deployment, the pipeline automatically triggers a `helm rollback` to the previous revision.


---

### 📄 Source: `devops_compliance_audit.md`
**Path:** `e:\Cores of ACE\polyglot-microservices-platform\docs\devops_compliance_audit.md`

# DevOps Compliance Audit: SOC2 & GDPR Adherence

This document details how the Polyglot Microservices Platform's infrastructure, specifically the Kubernetes Sandbox and GitHub CI/CD pipelines, adheres to SOC2 and GDPR compliance standards.

## 1. Introduction

The Polyglot Microservices Platform is designed with a "security-first" and "privacy-by-design" approach. Our infrastructure automation and runtime environments are constructed to meet the strict requirements of SOC2 (Systems and Organization Controls 2) and GDPR (General Data Protection Regulation).

## 2. Kubernetes Sandbox Environments

Our Kubernetes (K8s) sandbox environments isolate workloads to ensure data security, privacy, and integrity.

### 2.1 SOC2 Compliance in K8s
* **Logical Isolation (Security):** Workloads are isolated using Kubernetes Namespaces and NetworkPolicies. Network traffic is restricted to only explicitly allowed communication paths (Default Deny policies).
* **Access Control (Security):** Role-Based Access Control (RBAC) is strictly enforced. The principle of least privilege is applied to all service accounts and human operators.
* **Audit Logging (Security & Processing Integrity):** K8s API server audit logs are enabled and forwarded to a centralized, immutable SIEM solution. All actions (who did what, when) are tracked.
* **Vulnerability Scanning (Security):** Container images are scanned for known vulnerabilities (CVEs) before deployment. Running containers are monitored by runtime security tools (e.g., Falco).
* **Resource Quotas (Availability):** ResourceQuotas and LimitRanges prevent noisy neighbor problems and resource exhaustion, ensuring high availability.

### 2.2 GDPR Compliance in K8s
* **Data Minimization & Encryption (Privacy):** Persistent Volumes containing PII are encrypted at rest using KMS-managed keys. In-transit data is encrypted using TLS (mTLS via service mesh like Istio/Linkerd).
* **Ephemeral Sandboxes (Right to be Forgotten):** Sandbox environments are inherently ephemeral. Upon environment destruction, all associated data and persistent volumes are cryptographically wiped and deleted.
* **Geographic Locality (Data Residency):** K8s clusters can be provisioned in specific AWS/GCP regions to comply with data residency requirements (e.g., EU-only regions).

## 3. GitHub CI/CD Pipelines

Our CI/CD pipelines in GitHub Actions are designed to provide a secure and auditable path to production.

### 3.1 SOC2 Compliance in CI/CD
* **Change Management (Security & Processing Integrity):** All infrastructure and application changes are managed via version control (Git). Branch protection rules mandate code reviews, passing tests, and status checks before merging.
* **Separation of Duties (Security):** CI/CD pipelines utilize ephemeral runners and minimal-privilege OIDC (OpenID Connect) roles to interact with cloud providers. Developers do not have direct access to production deployment credentials.
* **Secret Management (Security):** Secrets are never hardcoded. GitHub Secrets or external secret managers (e.g., HashiCorp Vault, AWS Secrets Manager) are used and masked in logs.
* **Pipeline Auditability (Security):** All GitHub Actions workflow runs, logs, and artifacts are retained for audit purposes.

### 3.2 GDPR Compliance in CI/CD
* **No PII in Code or Logs (Privacy):** Automated checks (e.g., static analysis, pre-commit hooks) ensure no Personally Identifiable Information (PII) or secrets are committed to the repository or leaked into build logs.
* **Data Masking in Test Environments (Privacy):** CI pipelines deploying to test environments use sanitized or synthesized data. Production data containing PII is never used in CI/CD testing phases.

## 4. Continuous Monitoring and Compliance Automation
* **Infrastructure as Code (IaC) Scanning:** Tools like Checkov or tfsec scan Terraform/Helm configurations for misconfigurations and compliance violations before deployment.
* **Continuous Compliance:** Cloud Security Posture Management (CSPM) tools continuously monitor the runtime environment against SOC2 and GDPR control frameworks.

## 5. Conclusion
By leveraging strict isolation, zero-trust network policies, comprehensive auditing, and automated compliance checks within our Kubernetes and CI/CD pipelines, the Polyglot Microservices Platform maintains a robust security posture aligned with SOC2 and GDPR requirements.


---

### 📄 Source: `Dockerfilecpp.txt`
**Path:** `e:\Cores of ACE\polyglot-microservices-platform\src\cpp-processing-engine\Dockerfilecpp.txt`

# Stage 1: Build the C++ Webserver
FROM ubuntu:22.04 AS builder
RUN apt-get update && apt-get install -y g++ libseccomp-dev
WORKDIR /build
COPY src/ ./src/
RUN g++ -O3 -std=c++17 src/main.cpp -o engine_binary -pthread -lseccomp

# Stage 2: C++ Engine Runtime (Needs g++ to compile student code)
FROM ubuntu:22.04
RUN apt-get update && apt-get install -y g++ libseccomp-dev && rm -rf /var/lib/apt/lists/*
# 🚀 NEW: Create the restricted user and group with ID 10002
RUN groupadd -g 10002 sandboxuser && \
    useradd -u 10002 -g 10002 -m -s /bin/bash sandboxuser

WORKDIR /app
COPY --from=builder /build/engine_binary /app/engine_binary
EXPOSE 8080
CMD ["./engine_binary"]

---

### 📄 Source: `Dockerfilepython.txt`
**Path:** `e:\Cores of ACE\polyglot-microservices-platform\src\cpp-processing-engine\Dockerfilepython.txt`

# Stage 1: Build the C++ Webserver
FROM ubuntu:22.04 AS builder
RUN apt-get update && apt-get install -y g++ libseccomp-dev
WORKDIR /build
COPY src/ ./src/
RUN g++ -O3 -std=c++17 src/main.cpp -o engine_binary -pthread -lseccomp

# Stage 2: Python Engine Runtime (Ultra Lean - NO g++)
FROM ubuntu:22.04
RUN apt-get update && apt-get install -y python3 libseccomp-dev && rm -rf /var/lib/apt/lists/*
# 🚀 NEW: Create the restricted user and group with ID 10002
RUN groupadd -g 10002 sandboxuser && \
    useradd -u 10002 -g 10002 -m -s /bin/bash sandboxuser
WORKDIR /app
COPY --from=builder /build/engine_binary /app/engine_binary
EXPOSE 8080
CMD ["./engine_binary"]

---

### 📄 Source: `old_Dockerfile.txt`
**Path:** `e:\Cores of ACE\polyglot-microservices-platform\src\cpp-processing-engine\old_Dockerfile.txt`

# Use Ubuntu as the base OS
FROM ubuntu:22.04

# Install g++ (to compile the C++ server) and python3 (to run student code)
RUN apt-get update && \
    apt-get install -y g++ python3 && \
    rm -rf /var/lib/apt/lists/*

# Set the working directory inside the container
WORKDIR /app

# Copy the C++ source code from your local machine to the container
COPY src/ ./src/

# Compile the C++ Sandbox Engine (httplib needs -pthread)
RUN g++ -O3 -std=c++17 src/main.cpp -o engine_binary -pthread

# Expose the API port so Kubernetes can talk to it
EXPOSE 8080

# Command to run when the container starts
CMD ["./engine_binary"]

---

## 🧑‍💻 Role Perspective: Security & Compliance Officer

*This section aggregates knowledge critical for the **Security & Compliance Officer** function.*

### 📄 Source: `auth_identity_flow.md`
**Path:** `e:\Cores of ACE\polyglot-microservices-platform\docs\auth_identity_flow.md`

# Authentication and Identity Flow

## Overview
This document details the authentication and Role-Based Access Control (RBAC) strategy for the EdTech SaaS platform, focusing on OAuth2 flows, tenant context resolution, and authorization.

## 1. Identity Provider (IdP)
We will utilize a centralized Identity Provider (e.g., Keycloak or Auth0) to manage user identities, credentials, and SSO (Single Sign-On). 

### Key Capabilities:
- **SSO Integration**: Support for SAML/OIDC to allow Universities to connect their own Active Directory / Entra ID / Google Workspace.
- **Multi-Factor Authentication (MFA)**: Enforced based on tenant security policies.

## 2. Authentication Flow (OAuth 2.0 / OIDC)
We will use the **Authorization Code Flow with PKCE** for all front-end clients (Web and Mobile).

1. **Initiation**: User navigates to the app and clicks "Login".
2. **Redirection**: App redirects user to the IdP authorization endpoint.
3. **Authentication**: User logs in (via SSO or local credentials). The IdP resolves the user's primary `tenant_id`.
4. **Token Issuance**: IdP returns an Authorization Code to the app, which exchanges it for an `access_token` (JWT), `id_token`, and `refresh_token`.
5. **API Requests**: The front-end attaches the `access_token` in the `Authorization: Bearer <token>` header for all API calls to the backend microservices.

## 3. JWT Token Structure and Claims
The `access_token` must be a self-contained JSON Web Token (JWT) containing essential context to avoid constant database lookups at the API Gateway layer.

**Custom Claims:**
- `tid`: The `tenant_id` the user is currently operating under.
- `roles`: An array of RBAC roles assigned to the user within this tenant.
- `uid`: The unique user ID.

*Note: If a user belongs to multiple tenants (e.g., a visiting professor), the token must reflect the currently active tenant session. Switching tenants requires requesting a new token with the target tenant's scope.*

## 4. Role-Based Access Control (RBAC)
Authorization is decoupled into standard roles.

### Core Roles
- **Tenant_Admin**: Full configuration access for the University (billing, SSO setup, global policies).
- **Instructor**: Can create courses, grade assignments, and manage enrolled students.
- **Student**: Read-only access to enrolled courses, ability to submit assignments.
- **Platform_SuperAdmin**: Cross-tenant visibility for system operations and support (restricted to internal staff).

### Permission Resolution
1. **API Gateway**: Validates the JWT signature and expiration. Rate limits based on `tenant_id` and `uid`.
2. **Microservice**: Extracts `tid` and `roles` from the JWT. 
3. **Policy Enforcement**: The microservice checks if the endpoint's required permissions are satisfied by the user's `roles`. 
4. **Data Access**: The `tid` is passed to the database layer to enforce Row-Level Security (RLS).

## 5. Machine-to-Machine (M2M) Authentication
- Backend microservices communicating with each other will use the **Client Credentials Flow** to obtain M2M tokens.
- Services will pass the original user's JWT forward (Token Relay) to preserve tenant context across service boundaries.


---

### 📄 Source: `compliance_security_policy.md`
**Path:** `e:\Cores of ACE\polyglot-microservices-platform\docs\compliance_security_policy.md`

# Compliance & Security Policy

This document outlines the security architecture and compliance measures for the Polyglot EdTech Platform, with a strict focus on protecting student PII, securing code execution, and meeting GDPR/SOC2 standards.

## 1. Regulatory Compliance Frameworks

### 1.1 GDPR (General Data Protection Regulation)
*   **Data Minimization:** We collect only essential student data (Name, Email, Institutional ID).
*   **Right to Erasure (Right to be Forgotten):** Tenant Admins have tools to execute hard deletes of student records and associated code artifacts. Upon tenant subscription cancellation, all associated data is purged within 30 days.
*   **Data Residency:** Tenants can select their primary data region (e.g., EU-Central for European clients, US-East for American clients) during onboarding to ensure data does not leave the required jurisdiction.
*   **Consent Management:** Built-in configurable consent banners for tracking and cookies.

### 1.2 SOC 2 Type II Readiness
*   **Logical Access Controls:** Strict RBAC. All administrative access requires MFA and is routed through a VPN/Bastion host.
*   **Audit Logging:** Every critical action (tenant creation, user deletion, configuration changes) is logged immutably with timestamp, actor ID, and IP address.
*   **Change Management:** All code deployments go through mandatory CI/CD pipelines, automated SAST/DAST scanning, and peer review.
*   **Incident Response Plan:** Defined SLAs for security breach notifications (within 24 hours to affected tenants).

### 1.3 FERPA / COPPA (If applicable for K-12)
*   For K-12 tenants, the platform supports anonymized student accounts (e.g., "Student #412") where the institution retains the PII mapping, ensuring no minor data is held in plaintext by the platform.

## 2. Platform Security Architecture

### 2.1 Multi-Tenant Data Isolation
*   **Database Level:** PostgreSQL Row-Level Security (RLS) guarantees that queries explicitly require a `tenant_id` context. Alternatively, strict schema-per-tenant isolation for enterprise tiers.
*   **Storage Level:** AWS S3 / Cloud Storage buckets are partitioned by tenant, utilizing strict IAM policies to prevent cross-tenant object access.

### 2.2 Secure Code Execution (The Sandbox)
Executing untrusted code from users is the highest risk vector.
*   **Container Isolation:** Code is executed within ephemeral Docker/containerd instances running on locked-down Kubernetes nodes (e.g., using gVisor or Firecracker microVMs for strict kernel isolation).
*   **Network Blackholing:** Execution containers have `network=none` or strictly controlled egress via NetworkPolicies to prevent lateral movement, scanning of the internal VPC, or outbound DDoS participation.
*   **Resource Quotas:** Cgroups enforce hard limits on CPU, Memory, and PIDs (preventing fork bombs).
*   **Read-Only Filesystems:** The root filesystem of the execution container is read-only, with only a specific `/workspace` directory mounted as writable.

### 2.3 Data Encryption
*   **In Transit:** All traffic is enforced over TLS 1.3. WebSockets are secured via WSS.
*   **At Rest:** All databases and object storage are encrypted at rest using AES-256 (AWS KMS or equivalent). Passwords are hashed using Argon2 or bcrypt.

## 3. Vulnerability Management
*   Regular automated dependency scanning (e.g., Dependabot/Snyk).
*   Quarterly external penetration testing focusing on sandbox escape vulnerabilities and cross-tenant data access.
*   Bug Bounty program for responsible disclosure.


---

### 📄 Source: `security_threat_model.md`
**Path:** `e:\Cores of ACE\polyglot-microservices-platform\docs\security_threat_model.md`

# Security Threat Model: WASM & C++ K8s Sandboxes

## 1. Overview
The Polyglot Microservices Platform executes arbitrary, untrusted user code (submitted by students) in isolated environments. This threat model identifies the primary attack vectors targeting the execution engines (WASM and C++ K8s Sandboxes) and details our defense-in-depth mitigation strategies.

## 2. Threat Actors
- **Curious Students**: Attempting to bypass limits to gain unfair advantages or access hidden test cases.
- **Malicious Actors**: Attempting to compromise the host infrastructure, pivot to internal networks, or mine cryptocurrency.

## 3. Attack Vectors & Mitigation Strategies

### 3.1. Container Breakout / Privilege Escalation
**Threat**: A malicious C++ or WASM payload exploits a kernel vulnerability within the container runtime to escape onto the underlying Kubernetes node.
**Mitigations**:
- **Runtime Isolation**: Use secure, sandboxed container runtimes such as gVisor (`runsc`) or Kata Containers for all user-code execution pods.
- **Privilege Dropping**: All execution pods must run with `securityContext.privileged: false` and `allowPrivilegeEscalation: false`.
- **User Permissions**: Pods must run as an unprivileged, non-root user (`runAsNonRoot: true`).
- **Seccomp/AppArmor**: Apply strict Seccomp profiles blocking unexpected syscalls (e.g., `ptrace`, `kexec`).

### 3.2. Network Lateral Movement
**Threat**: The sandbox pod acts as a pivot point to scan the internal K8s cluster network, attacking the FastAPI backend, Database (PostgreSQL), or external services.
**Mitigations**:
- **Kubernetes NetworkPolicies**: Implement a default-deny NetworkPolicy for the sandbox namespace.
  - **Egress**: Completely block egress internet access. The pod should only be able to reply to the task broker on specific ports or use local IPC/UNIX sockets if architected that way.
  - **Ingress**: Only allow incoming connections from the specific Sandbox Worker/Orchestrator pods.
- **Namespace Isolation**: Execute all student workloads in a dedicated `tenant-sandboxes` namespace with no access to the `platform-core` namespace.

### 3.3. Resource Exhaustion (Denial of Service)
**Threat**: A fork bomb, memory leak, or infinite loop consumes all node resources, causing legitimate workloads to crash or preventing other students from submitting code.
**Mitigations**:
- **K8s Resource Limits**: Enforce strict `requests` and `limits` for CPU and Memory in the PodSpec (e.g., 250m CPU, 128Mi RAM per sandbox).
- **Timeouts**: The orchestrator must kill the container execution if it exceeds a hard time limit (e.g., 5000ms).
- **ResourceQuotas**: Apply a `ResourceQuota` at the namespace level to limit the maximum number of concurrent sandbox pods to prevent cluster-wide starvation.

### 3.4. WASM Specific Threats
**Threat**: Maliciously crafted WASM binaries designed to exploit the WASM runtime engine (e.g., Wasmtime or Wasmer) via memory out-of-bounds reads/writes.
**Mitigations**:
- **Linear Memory Limits**: Strictly bound the WASM linear memory pool (e.g., max 64MB).
- **Instruction Counting**: Use WASM instruction counting/fuel to prevent infinite loops (execution stops when fuel runs out).
- **Disabled WASI Features**: Disable all unnecessary WebAssembly System Interface (WASI) capabilities. Disable filesystem access, environment variable reads, and networking entirely unless specifically required for a localized test context.

## 4. Telemetry and Alerting
To detect active exploitation attempts:
- Monitor container `OOMKilled` metrics via Prometheus. Frequent OOM kills from a specific user indicate resource exhaustion attempts.
- Monitor NetworkPolicy drop metrics. Any attempted outbound connection from a sandbox should trigger a high-severity security alert in Slack.


---

### 📄 Source: `gui_security_and_io_model.md`
**Path:** `e:\Cores of ACE\polyglot-microservices-platform\src\gui-processing-engine\gui_security_and_io_model.md`

# GUI Execution Sandbox: Architecture, I/O, & Security Testing

This document provides a deep dive into how the Polyglot GUI Sandbox works under the hood, how the WebSocket I/O streams visual data, and how the system is fortified against malicious attackers. It also provides testing scenarios to validate these claims.

---

## 1. The Execution Payload (What is sent?)

When a user clicks "Run" on a GUI app (Java, Python, C++), the frontend sends an HTTP `POST` request to the API Gateway, which routes it to the K8s Orchestrator, and finally to the `gui-processing-engine` container running on Port 8080.

### JSON Payload Structure:
```json
{
    "project_id": "demo_project_123",
    "language": "cpp-opengl",
    "files": {
        "main.cpp": "#include <GL/glew.h>\nint main() { ... }"
    }
}
```
**How it works:**
1. The `gui_server.py` receives this payload.
2. It dynamically creates a folder (`/tmp/gui_project_demo_project_123`).
3. It saves the `main.cpp` string into an actual file.
4. It compiles and executes the file using the specified `language` rules.

---

## 2. The WebSocket I/O Architecture (How does it stream?)

Unlike algorithmic tasks that stream `stdout` (text) over terminal web sockets, graphical tasks stream **pixels and mouse/keyboard events** using the VNC protocol.

### The Streaming Pipeline:
1. **Xvfb (X Virtual Framebuffer):** Creates an invisible, hardware-agnostic 3D virtual monitor inside the container (`DISPLAY :99` at `1024x768x24` resolution).
2. **User Code Execution:** The user's Java/Python/C++ code executes and paints windows/pixels onto this invisible `:99` monitor.
3. **x11vnc:** An internal server that takes 30+ screenshots per second of the `:99` monitor and translates them into the raw VNC (RFB) protocol.
4. **websockify:** Browsers cannot read raw VNC TCP streams. `websockify` intercepts the VNC stream (Port 5900) and wraps it inside a WebSocket stream (Port 6080).
5. **noVNC (Frontend):** A JavaScript library in the user's browser connects to the WebSocket (Port 6080), unwraps the VNC packets, draws the pixels on an HTML5 `<canvas>`, and sends back user Mouse/Keyboard clicks to the container.

---

## 3. Security & Attacker-Proofing (Threat Model)

Allowing users to run arbitrary C++ or Java code on your cloud infrastructure is inherently dangerous. Here is how we have attacker-proofed the GUI Engine:

> [!CAUTION]
> **Threat:** A user writes C++ code to read server passwords (`std::ifstream("/etc/shadow")`) or modifies the internal `gui_server.py`.

### Security Guardrails Implemented:
1. **Unprivileged Execution (User Dropping):**
   Even though the container starts as `root` (to initialize Xvfb and networking), `gui_server.py` explicitly drops privileges before compiling or running user code.
   ```python
   # Inside gui_server.py
   subprocess.Popen(
       cmd, 
       user="sandboxuser",  # Maps to UID 10002
       group="sandboxuser"
   )
   ```
   **Result:** The attacker code runs as `sandboxuser`. They cannot read `/etc/shadow`, install packages, or crash the container.

2. **Isolated Filesystem (`chown` Jail):**
   The `/tmp/gui_project_*` directory is specifically `chown`ed to `sandboxuser:sandboxuser`. The attacker can only read/write to their own temporary folder. They cannot modify `/app/gui_server.py` to hijack other users' sessions.

3. **Scale-to-Zero Timeout Guard:**
   If an attacker writes an infinite `while(true)` loop to drain Cloud CPU/RAM, the `Scale-to-Zero Monitor` running on a separate thread checks `last_activity_time`. If 10 minutes pass without a new API request, the container automatically kills itself.

---

## 4. How to Test & Confirm Features

You can manually verify these security and architecture features by running malicious or structural tests in the sandbox.

### Test A: The "Escape the Sandbox" Security Test
Let's try to read the sensitive `/etc/shadow` file using Python inside the GUI engine.

**Payload to send via Postman/cURL to `localhost:8085/execute`:**
```json
{
    "project_id": "hack_test",
    "language": "python-tk",
    "files": {
        "main.py": "import tkinter as tk\nroot = tk.Tk()\ntry:\n    with open('/etc/shadow', 'r') as f:\n        data = f.read()\nexcept Exception as e:\n    data = str(e)\nlabel = tk.Label(root, text=data, font=('Arial', 14), fg='red')\nlabel.pack()\nroot.mainloop()"
    }
}
```
**Expected Result:** When you connect to VNC, the Tkinter window will pop up in bright red saying: `Permission denied: '/etc/shadow'`. This proves the `sandboxuser` implementation is active and attacker-proof.

### Test B: The "Hot Reload" Test
Proves that updating code does not require killing the container.
1. Send a payload to run a "Red Square" in Python Tkinter.
2. While the Red Square is visible in the browser, send a new payload to run a "Blue Triangle".
3. **Expected Result:** The internal `kill_current_app()` will instantly terminate the Red Square process and spawn the Blue Triangle, while your WebSocket VNC connection never drops.

### Test C: The Scale-to-Zero Test
Proves the container destroys itself to save Cloud RAM.
1. Run any of the manual test scripts (`run_live_test_java.py`).
2. Wait exactly 10 minutes.
3. Check the container logs: `docker logs test-gui-pod`.
4. **Expected Result:** You will see `Idle timeout reached. Committing Seppuku to save RAM...` and the container will automatically stop existing.


---

## 🧑‍💻 Role Perspective: QA & Testing Lead

*This section aggregates knowledge critical for the **QA & Testing Lead** function.*

### 📄 Source: `gui_pod_testing_summary.md`
**Path:** `e:\Cores of ACE\polyglot-microservices-platform\docs\gui_pod_testing_summary.md`

# Kubernetes GUI Pod টেস্টিং এবং কানেকশন সামারি

এই ডকুমেন্টটিতে আমরা ধাপে ধাপে আলোচনা করেছি কীভাবে একটি ক্লাউড-ভিত্তিক কুবারনেটিস (Kubernetes) পডের ভেতরে ঢুকে তার গ্রাফিক্স বা GUI এনভায়রনমেন্ট টেস্ট করতে হয়, ভার্চুয়াল মনিটরের সাথে কানেক্ট করতে হয় এবং কোড রান করে তার আউটপুট দেখতে হয়।

---

## ১. প্রাথমিক উদ্দেশ্য (Initial Goal)
আমাদের মূল লক্ষ্য ছিল প্রি-ওয়ার্মড (Pre-warmed) পডগুলোর ভেতরে ঢুকে চেক করা যে তারা ঠিকমতো কাজ করছে কিনা। বিশেষ করে, সোর্স কোড ইনজেক্ট করার আগে পডগুলোতে **Java Swing** এবং **C++ OpenGL** এর মতো গ্রাফিকাল (GUI) অ্যাপ্লিকেশন চালানোর জন্য প্রয়োজনীয় এনভায়রনমেন্ট প্রস্তুত আছে কিনা তা নিশ্চিত করা।

## ২. এনভায়রনমেন্ট ইন্সপেকশন ও টেস্টিং (Inspection & Testing)
পডের টার্মিনালে (Freelance IDE এর মাধ্যমে) ঢোকার পর আমরা নিচের কাজগুলো করি:
* **প্রাথমিক টেস্ট:** আমরা জাভার `GraphicsEnvironment.isHeadless()` মেথড ব্যবহার করে একটি ছোট `TestGUI.java` ফাইল বানাই। প্রথমবার রান করলে এটি `Headless` (অর্থাৎ ডিসপ্লে নেই) এরর দেয়। C++ এর জন্য `glxinfo` কমান্ড রান করলেও `unable to open display` এরর আসে।
* **সমস্যা চিহ্নিতকরণ:** আমরা পডের ডিরেক্টরিতে `start_desktop.sh` এবং `gui_server.py` ফাইলগুলো খুঁজে পাই। এগুলো দেখে আমরা বুঝতে পারি পডটিতে গ্রাফিক্স সাপোর্ট আছে, কিন্তু টার্মিনালটি জানে আধুনিক "ডিসপ্লে" ব্যবহার করতে হবে।
* **সমাধান:** আমরা টার্মিনালে `export DISPLAY=:99` সেট করে আবার টেস্ট করি। এরপর চমৎকারভাবে জাভা `NOT Headless` রিটার্ন করে এবং C++ OpenGL-এর সফটওয়্যার রেন্ডারিং (`llvmpipe`) পারফেক্টলি কাজ করে!

## ৩. ক্লাউড মনিটরের সাথে কানেকশন (Connecting to Cloud Monitor)
টেস্ট পাস করার পরও আমাদের ফিজিক্যাল মনিটরে কোনো পপ-আপ আসেনি। এর কারণ হলো, পডের ভেতরে উইন্ডো ওপেন হয় একটি **"ভার্চুয়াল ডিসপ্লেতে" (Xvfb)**। 
* `start_desktop.sh` ফাইল থেকে আমরা জানতে পারি যে, পডের ভেতরে NoVNC নামের একটি সার্ভিস `6080` পোর্টে এই ভার্চুয়াল স্ক্রিনটিকে লাইভ স্ট্রিম করছে।
* এই ক্লাউড মনিটরটি নিজের কম্পিউটারে দেখার জন্য আমরা লোকাল উইন্ডোজ মেশিন থেকে কুবারনেটিসের পোর্ট-ফরোয়ার্ডিং (Port-Forwarding) ব্যবহার করি:
  ```bash
  kubectl port-forward pod/gui-engine-8566949454-vr7xh 6080:6080 -n eci-sandboxes
  ```
* এরপর লোকাল ব্রাউজারে `http://localhost:6080/vnc.html`-এ গিয়ে আমরা পডের ভেতরের সম্পূর্ণ লিনাক্স ডেস্কটপ দেখতে সক্ষম হই।

## ৪. পডের ভেতর থেকে কোড ইনজেক্ট করা (Injecting Code)
পডের ভেতরে `gui_server.py` নামে একটি FastAPI সার্ভার (পোর্ট 8080) ব্যাকগ্রাউন্ডে চলছিল, যার কাজ হলো কোড রিসিভ করে তা রান করা।
* আমরা পডের টার্মিনাল থেকে `curl` এবং Python স্ক্রিপ্ট (যেমন `run_opengl_clock.py`) ব্যবহার করে সার্ভারটিতে Python Tkinter, Java Swing এবং C++ OpenGL-এর বিভিন্ন কোড পাঠাই।
* সার্ভারটি কোডগুলো রিসিভ করে, প্রয়োজন অনুযায়ী কম্পাইল করে এবং সিকিউরিটির জন্য `sandboxuser` হিসেবে ভার্চুয়াল ডিসপ্লেতে (DISPLAY=:99) রান করে দেয়।

## ৫. ক্লায়েন্ট সাইডে আউটপুট দেখা (Viewing Results on Client Side)
যেহেতু আমরা আগেই আমাদের ব্রাউজারের সাথে পডের VNC সার্ভার কানেক্ট করে রেখেছিলাম, তাই টার্মিনাল থেকে যখনই কোনো কোড ইনজেক্ট করা হচ্ছিল, সাথে সাথেই আমরা আমাদের ব্রাউজারের স্ক্রিনে তার ফলাফল দেখতে পাচ্ছিলাম। 
উদাহরণস্বরূপ, C++ এর স্ক্রিপ্টটি রান করার সাথে সাথেই আমাদের ব্রাউজারের লিনাক্স ডেস্কটপে একটি চমৎকার **এনালগ ঘড়ি (Analog Clock)** পপ-আপ হিসেবে ভেসে ওঠে। 

---

**উপসংহার:**
এই পুরো প্রক্রিয়ার মাধ্যমে আমরা সফলভাবে প্রমাণ করেছি যে, প্রি-ওয়ার্মড পডগুলো যেকোনো ধরনের হেভিওয়েট GUI অ্যাপ্লিকেশন রিসিভ, এক্সিকিউট এবং ক্লায়েন্টকে ভিজ্যুয়ালি দেখানোর জন্য প্রোডাকশন-রেডি অবস্থায় আছে।


---

### 📄 Source: `TESTING_VALIDATION.md`
**Path:** `e:\Cores of ACE\polyglot-microservices-platform\docs\TESTING_VALIDATION.md`

# QA & Developer Testing Validation Guide

This guide provides step-by-step validation protocols for junior developers and QA testers to verify the system infrastructure.

---

## Test 1: AI Worker Smoke Test (Local Development)

**1. Purpose:** Ensure the Python AI worker container builds successfully, boots up, and exposes its health endpoint without crashing.

**2. Setup Instructions:**
1. Open your terminal.
2. Navigate to the project root directory.
3. Run the following command exactly as written:
   `docker compose -f compose/docker-compose.dev.yml up -d --build`

**3. Expected Result:**
The terminal will download packages and display `[+] Running X/X`. Finally, it should say `Started` for the `dev-workspace` or `ai-worker` service. 

**4. Verification Checkpoint:**
Run this command in your terminal:
`curl http://localhost:8000/health`

**Expected Output:**
`{"status": "healthy"}`

**5. Common Failure Cases:**
* **Error:** `bind: address already in use` 
  * *Why:* Another application is using port 8000.
* **Error:** `Connection refused`
  * *Why:* The container crashed immediately after starting.

**6. Troubleshooting Steps:**
1. Check running containers: `docker ps`
2. If the container is missing, check the crash logs: `docker logs <container_name>`
3. Look for Python tracebacks like `ModuleNotFoundError` or `SyntaxError`.

**7. Pass/Fail Criteria:**
* **PASS:** The `curl` command returns a 200 OK status with the JSON healthy payload within 10 seconds.
* **FAIL:** Timeout, Connection Refused, or an HTTP 500 status code.

---

## Test 2: Infrastructure Resource Limits Verification

**1. Purpose:**
Verify that the production containers respect the CPU and Memory limits defined in our architecture to prevent system starvation.

**2. Setup Instructions:**
1. Run the production compose file:
   `docker compose -f compose/docker-compose.prod.yml up -d`

**3. Verification Checkpoint:**
Run the Docker stats command to view active resource constraints:
`docker stats --no-stream`

**4. Expected Result:**
Look at the `LIMIT` column. The AI worker should show a memory limit of `4GiB` and the C++ engine should show `2GiB`.

**5. Pass/Fail Criteria:**
* **PASS:** Limits match the production configuration exactly.
* **FAIL:** Memory limits show `0B` or the maximum RAM of your host machine (indicating no constraints were applied).

---

## 🧑‍💻 Role Perspective: Frontend & UI/UX Designer

*This section aggregates knowledge critical for the **Frontend & UI/UX Designer** function.*

### 📄 Source: `wireframes_mockups.md`
**Path:** `e:\Cores of ACE\polyglot-microservices-platform\docs\wireframes_mockups.md`

# UI Wireframes & Layout Structure

This document outlines the structural layout of the Polyglot Microservices Platform frontend. It breaks down the spatial arrangement of the Core Dashboard and the Web IDE.

## 🖥️ 1. Core Dashboard Layout

The dashboard is the landing page where users manage their workspaces and select challenges.

```text
+-----------------------------------------------------------------------------+
|  [Logo] Polyglot Platform        [Dashboard] [Challenges]    [User Profile] |
+-----------------------------------------------------------------------------+
|                                                                             |
|  Welcome back, Developer!                                                   |
|                                                                             |
|  +---------------------------+  +----------------------------------------+  |
|  |  Quick Start              |  |  Active Workspaces                     |  |
|  |                           |  |                                        |  |
|  |  [ ] Python 3.11          |  |  1. Data Structures (C++)   [Resume]   |  |
|  |  [ ] C++ 17               |  |  2. ML Pipeline (Python)    [Resume]   |  |
|  |  [ ] Go 1.21              |  |                                        |  |
|  |                           |  |                                        |  |
|  |  [ Create Workspace ]     |  |  [ View All Workspaces ]               |  |
|  +---------------------------+  +----------------------------------------+  |
|                                                                             |
+-----------------------------------------------------------------------------+
```

## 💻 2. Web IDE & Execution Interface

This is the primary workspace where coding and execution happen. It adopts a modern, VS Code-like three-pane layout.

```text
+-----------------------------------------------------------------------------+
| [<- Back]  Workspace: Data Structures                 [Save]  [Run Code >]  |
+-----------------------------------------------------------------------------+
|               |                                                             |
|  Files        |   main.cpp  x                                               |
|  [-] src      |-------------------------------------------------------------|
|    - main.cpp |  1 | #include <iostream>                                    |
|    - utils.h  |  2 |                                                        |
|               |  3 | int main() {                                           |
|  [-] data     |  4 |     std::cout << "Hello Polyglot!" << std::endl;       |
|    - input.txt|  5 |     return 0;                                          |
|               |  6 | }                                                      |
|               |  7 |                                                        |
|               |  8 |                                                        |
|               |  9 |                                                        |
|               | 10 |                                                        |
|---------------+-------------------------------------------------------------|
|  Standard In  |   Terminal Output (xterm.js)                                |
|---------------|-------------------------------------------------------------|
|               |   $ Provisioning C++ Sandbox... Done.                       |
|               |   $ Compiling main.cpp... Done.                             |
|               |   $ Executing...                                            |
| [Provide      |                                                             |
|  input here]  |   Hello Polyglot!                                           |
|               |                                                             |
|               |   [Process exited with code 0 in 0.42s]                     |
|               |                                                             |
+-----------------------------------------------------------------------------+
```

### Layout Components

1.  **Top Navigation Bar:**
    *   Breadcrumbs and back button.
    *   Workspace Title.
    *   Action Buttons: `Save`, `Run Code`. The `Run Code` button is the primary Call To Action (CTA).

2.  **Left Sidebar (File Explorer / Inputs):**
    *   **Upper half:** File tree for multi-file support (if applicable).
    *   **Lower half:** A simple text area for defining Standard Input (`STDIN`) to be piped into the executing program.

3.  **Main Content Area (Code Editor):**
    *   Monaco Editor (or similar) providing syntax highlighting, line numbers, and basic auto-completion.
    *   Tabbed interface for editing multiple files.

4.  **Bottom Pane (Interactive Terminal):**
    *   Powered by `xterm.js`.
    *   Receives real-time chunks via WebSocket.
    *   Displays system messages (e.g., "Provisioning..."), standard output (`STDOUT`), standard error (`STDERR`), and final execution metrics (exit code, duration).


---

### 📄 Source: `POSTGRES_MIGRATION_GUIDE.md`
**Path:** `e:\Cores of ACE\polyglot-microservices-platform\src\api-gateway\alembic\POSTGRES_MIGRATION_GUIDE.md`

# Production Database Migration Guide (PostgreSQL)

During Phase 3 development, we encountered limitations with SQLite when Alembic attempted to generate migrations for `ALTER TABLE` commands (specifically altering primary keys to `UUID`). SQLite has very limited support for `ALTER TABLE`.

When deploying this application to Production with PostgreSQL, Alembic's autogenerate and upgrade features will work natively because PostgreSQL fully supports robust `ALTER` commands and the `UUID` data type.

## Steps for Production Deployment

1. **Configure Postgres DSN**
   Ensure your `.env` file points `DATABASE_URL` to the production PostgreSQL cluster.
   `DATABASE_URL=postgresql://user:password@db-host:5432/polyglot`

2. **Generate Initial Production Revision**
   If this is the first deployment to the Postgres database, run:
   ```bash
   alembic revision --autogenerate -m "Initial Postgres Schema"
   ```

3. **Handling UUIDs in Postgres**
   Postgres handles UUIDs natively via `sqlalchemy.dialects.postgresql.UUID`. Ensure that the `gen_random_uuid()` extension is enabled if you are generating UUIDs at the database level:
   ```sql
   CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
   -- or in newer Postgres versions:
   CREATE EXTENSION IF NOT EXISTS pgcrypto;
   ```

4. **Running Migrations**
   ```bash
   alembic upgrade head
   ```

## Downgrades & Rollbacks
If a schema migration fails during CI/CD, use:
```bash
alembic downgrade -1
```
PostgreSQL supports transactional DDL (unlike MySQL), meaning if a migration fails halfway through, the entire schema change is rolled back automatically. This guarantees zero-downtime consistency!


---

## 🧑‍💻 Role Perspective: General Documentation

*This section aggregates knowledge critical for the **General Documentation** function.*

### 📄 Source: `Gantt Chart.md`
**Path:** `e:\Cores of ACE\polyglot-microservices-platform\Gantt Chart.md`

```mermaid
gantt
    title ECI Platform - Execution Roadmap
    dateFormat  YYYY-MM-DD
    
    section Phase 1-5: Core & Sandbox
    Docker, K8s, Clean Arch       :done,    core1, 2026-05-01, 10d
    C++ Secure Sandbox Interfaces :done,    sand1, 2026-05-11, 4d

    section Phase 6: Orchestrator
    K8s Dynamic Provisioning      :done,    orch1, 2026-05-15, 1d
    WebSocket Streaming           :done,    orch2, after orch1, 1d
    Tech Debt: C++ Dockerization  :done,    orch3, 2026-05-17, 1d
    Tech Debt: K8s Service Mesh   :done,    orch4, after orch3, 1d

    section Phase 7: Web UI
    Next.js Frontend              :active,  ui1, 2026-05-18, 5d
```

---

### 📄 Source: `README.md`
**Path:** `e:\Cores of ACE\polyglot-microservices-platform\README.md`

# Polyglot Microservices Platform

An industry-grade, highly scalable code execution and Capture The Flag (CTF) platform. This system utilizes a secure microservices architecture to dynamically spin up isolated, resource-constrained execution environments on demand using Kubernetes.

## 🎯 Core Vision Review
The objective of this platform is to provide a zero-trust, high-performance backend capable of executing untrusted code safely. By leveraging a microservices architecture, the system guarantees that the web frontend, the API routing layer, and the execution layer remain strictly decoupled. The eventual integration with a modern Next.js frontend will provide a seamless, real-time feedback loop for users interacting with code challenges or security environments.

## 🏗️ System Architecture

* **API Gateway (FastAPI):** Acts as the ingress controller, managing WebSocket connections and routing execution payloads.
* **Environment Orchestrator (FastAPI):** Authenticates with the Kubernetes Control Plane using RBAC ServiceAccounts to dynamically provision isolated Pods.
* **Secure Execution Sandbox (C++ / Ubuntu):** An immutable container that drops root privileges (`setuid`), restricts system resources (`setrlimit`), and executes untrusted code natively.
* **Infrastructure (Kubernetes):** Manages the lifecycle, networking, and DNS resolution of all microservices.

## 🐛 Bug Ledger & Fixing Methodology

Throughout the development and integration lifecycle, several critical architectural boundaries were identified and resolved. 

### 1. The "Walled Garden" DNS Disconnect
* **Symptom:** `[Errno 11001] getaddrinfo failed` and K8s internal IP routing failures.
* **Root Cause:** Running microservices on a hybrid environment (Host OS Windows vs. K8s Subnet). Windows cannot natively resolve K8s internal DNS (CoreDNS) or route to `10.244.x.x` IPs.
* **Resolution:** Enforced strict "Local = Production" parity. All APIs were containerized and deployed *inside* the Kubernetes cluster using `Deployment` and `Service` manifests, ensuring native internal Service Mesh communication.

### 2. The Sandbox "Silent Death" (exit_code: 1)
* **Symptom:** C++ sandbox returned `exit_code: 1` with completely empty stdout/stderr payloads when attempting to execute Python scripts.
* **Root Cause:** Twofold error in system calls:
    1.  The `exec` command utilized a non-existent binary path (`/usr/local/bin/python3`).
    2.  The parent process failed to read the redirected file descriptors after the child process crashed.
* **Resolution:** Patched `PythonStrategy.hpp` to utilize the absolute APT path (`/usr/bin/python3`), catch all `errno` signals via `strerror(errno)`, and forcefully read the output text buffers regardless of the child's exit state.

### 3. The Virtual Memory Choke
* **Symptom:** Python interpreter failed to boot entirely, resulting in immediate segmentation faults.
* **Root Cause:** `RLIMIT_AS` was restricted to 128MB. Modern Python 3 requires >200MB of virtual address space simply to map shared C libraries and the dynamic linker.
* **Resolution:** Increased the virtual memory limit (`MAX_MEMORY_MB`) to 512MB in `SecurityContainer.hpp` to allow the interpreter to initialize, while retaining strict CPU time limitations.

## 🚀 Deployment Instructions

1.  Build the C++ Sandbox Engine:
    `docker build -t eci-cpp-engine:latest -f docker/runtime/Dockerfile.cpp-engine .`
2.  Build the Microservices:
    `docker build -t eci-api-gateway:latest -f src/api-gateway/Dockerfile src/api-gateway/`
    `docker build -t eci-orchestrator:latest -f src/environment-orchestrator/Dockerfile src/environment-orchestrator/`
3.  Deploy to Kubernetes:
    `kubectl apply -f k8s/eci-cluster-deployment.yaml`

---

---

### 📄 Source: `architectural_graphs_hierarchy.md`
**Path:** `e:\Cores of ACE\polyglot-microservices-platform\docs\architectural_graphs_hierarchy.md`

# Architectural Graph Hierarchy: Polyglot Microservices Platform

This document breaks down the Core Parts into top-level to bottom-level (leaf node) graphs, and then provides separate detailed graphs for critical leaf nodes, following max industry standards.

---

## 🏛️ CORE PART 1: Classroom Actions (Top-Level to Bottom-Level)

```mermaid
graph TD
    C1[Core 1: Classroom Actions] --> CM[Course Management]
    C1 --> AG[Assignments & Grading]
    C1 --> LE[Live Environments]

    CM --> R[Resources & Files]
    CM --> A[Announcements]
    CM --> EN[Enrollment & RBAC]

    AG --> TD[Task Distribution]
    AG --> AUTO[Auto-Grader Pipeline]
    AG --> MR[Manual Teacher Review]

    LE --> NB[Jupyter-style Notebooks]
    LE --> ME[Monitored Exam Workspace]
```

### 🔍 Leaf Node Deep-Dive: `Auto-Grader Pipeline`
```mermaid
flowchart LR
    Submit[Student Submits Code] --> Val[Auth & Rate Limit]
    Val --> Fetch[Fetch Hidden Test Cases]
    Fetch --> Exec[Route to Sandbox]
    Exec --> Match[I/O Matching / AST Parse]
    Match --> Res[Save Result to DB]
    Res --> Stream[WebSocket Update to UI]
```

### 🔍 Leaf Node Deep-Dive: `Monitored Exam Workspace`
```mermaid
flowchart TD
    MEW[Monitored Exam Workspace] --> Pre[1. Pre-Exam State]
    MEW --> Dur[2. Active Execution State]
    MEW --> Post[3. Post-Exam State]

    Pre --> ID[Verify Identity & JWT]
    Pre --> Lock[Lockdown Browser / Fullscreen]

    Dur --> Ed[Restricted Monaco Editor]
    Dur --> Run[Execute via WASM only]
    Dur --> Track[Tab-Switching / Copy-Paste Tracker]

    Post --> Agg[Aggregate Session Logs]
    Post --> Final[Trigger Final Grading]
```

---

## 🛠️ CORE PART 2: Dev Workspace (Top-Level to Bottom-Level)

```mermaid
graph TD
    C2[Core 2: Dev Workspace] --> UI[Workspace UI / IDE]
    C2 --> PM[Project & State Management]
    C2 --> EX[Execution Engine Layer]

    UI --> ED[Monaco Code Editor]
    UI --> FE[File Explorer UI]
    UI --> TERM[xterm.js Terminal]

    PM --> GH[GitHub Integration / Sync]
    PM --> PS[Persistent Cloud Storage Volume]
    PM --> LS[Local / Ephemeral State]

    EX --> WR[WASM Client-Side Router]
    EX --> GW[API Gateway / Auth Router]
    EX --> K8S[K8s Cloud Sandbox Pods]
```

### 🔍 Leaf Node Deep-Dive: `Execution Engine Layer (Hybrid Model)`
```mermaid
flowchart TD
    Client[Client Action: Run Code] --> Auth[OAuth2 Validation]
    Auth --> Router{Task Weight Router}
    
    Router -- Lightweight / Standard --> WASM[Local Browser WASM Engine]
    
    Router -- ML / GPU / Heavy --> AGW[API Gateway]
    AGW --> Redis[(Redis Queue)]
    Redis --> Orch[Environment Orchestrator]
    Orch --> Pod[Pre-Warmed C++ Sandbox Pod]
    
    WASM --> Term[Stream to Terminal]
    Pod -->|WebSocket| Term
```

---

## 🏆 CORE PART 3: Events / Competition Organizer (Top-Level to Bottom-Level)

```mermaid
graph TD
    C3[Core 3: Events Organizer] --> OS[Online Seminars]
    C3 --> CP[Competitive Programming]
    C3 --> CTF[Capture The Flag]

    OS --> V[Video/Audio Stream]
    OS --> C[Live Chat]

    CP --> SB[Real-time Scoreboard]
    CP --> Sub[Submission Queue]

    CTF --> CH[Challenge Vault]
    CTF --> INF[Dynamic Target Infrastructure]
```

### 🔍 Leaf Node Deep-Dive: `Dynamic Target Infrastructure (CTF)`
```mermaid
flowchart LR
    Start[Student Starts Challenge] --> Req[Request Vulnerable Target]
    Req --> K8S[K8s API Call]
    K8S --> IsoPod[Provision Isolated Pod]
    IsoPod --> IP[Assign Private IP]
    IP --> VPN[Student connects via VPN/Web Proxy]
```


---

### 📄 Source: `existing_project_mapping_strategy.md`
**Path:** `e:\Cores of ACE\polyglot-microservices-platform\docs\existing_project_mapping_strategy.md`

# Project Mapping Strategy: Visualizing Your Existing Code in the New Architecture

This document is designed to help you map your **already built** project (the C++ sandbox, K8s orchestrator, API gateway) into the newly generated Architectural Graphs. 

To achieve "max industry standard" alignment, you need to ask yourself the following critical questions. These questions act as the bridge between your existing code and the new EdTech SaaS vision.

---

## 1. Mapping `src/cpp-processing-engine` (The Core Sandbox)
**Where it fits:** Core 2 (Dev Workspace) -> Execution Engine Layer -> `K8s Cloud Sandbox Pods` leaf node.

**Questions you must ask to map it perfectly:**
1. *Multi-Tenancy Check:* Does my `main.cpp` or C++ Security Container need to know which tenant (University) is running the code, or is the `tenant_id` handled entirely by the API Gateway before it hits the sandbox?
2. *Resource Limits:* My sandbox currently limits memory to 512MB and CPU to 5s. If a student is running a Jupyter-style ML Notebook (Core 1), do I need to create a *new* C++ Strategy (e.g., `MLStrategy.hpp`) with higher resource limits (GPU, 4GB RAM)?
3. *Network Policies:* My `seccomp-bpf` filter blocks all networking. For CTF events (Core 3), do I need to temporarily disable this filter so students can run networking commands (like `curl` or `nmap`), or do we use a completely different image for CTF pods?

## 2. Mapping `src/api-gateway` (`execution_ws.py`)
**Where it fits:** Core 2 (Dev Workspace) -> Execution Engine Layer -> `API Gateway / Auth Router`. Also acts as the bridge for Core 1 (Auto-Grader Pipeline).

**Questions you must ask to map it perfectly:**
1. *WASM Routing:* Currently, `execution_ws.py` pushes everything to Redis. How do I intercept the WebSocket request to say: "Wait, this is a simple C++ loop. Don't send to Redis. Tell the frontend to execute it locally via WASM"?
2. *Auth Injection:* How do I modify the FastAPI WebSocket to validate an OAuth2 JWT token *before* it accepts the WebSocket connection, ensuring unauthenticated users can't trigger K8s pods?
3. *Auto-Grader Connection:* When `execution_ws.py` finishes running code, how does it know if this was a "Free Dev Workspace" run or a "Classroom Assignment" run? If it's an assignment, it needs to trigger the `Auto-Grader Pipeline` leaf node before returning the result.

## 3. Mapping `k8s/` and `src/environment-orchestrator`
**Where it fits:** Supports both Core 1 (Notebooks) and Core 2 (Cloud Sandbox), and Core 3 (CTF Dynamic Targets).

**Questions you must ask to map it perfectly:**
1. *Stateful vs Stateless:* My `08-prewarmed-engines.yaml` provisions stateless, ephemeral pods. For the "Jupyter-like Notebooks" (Core 1), how do I modify the Orchestrator to provision a *StatefulSet* pod that stays alive and retains variables for 1 hour?
2. *CTF Provisioning:* My orchestrator uses a pre-warmed pool. For CTFs (Core 3), should the Orchestrator dynamically deploy unique Helm charts (representing vulnerable machines) on-demand instead of pulling from a pre-warmed pool?
3. *Observability Integration:* Where do I inject Prometheus metrics into `main.py` (the orchestrator) so I can see exactly how many pods are active per University/Tenant in Grafana?

---

### How to use this document in the future:
When you start coding in your next session, open this file and `architectural_graphs_hierarchy.md`. Take one of these questions (e.g., "WASM Routing in API Gateway") and tackle it as a single sprint task. This ensures your existing code perfectly morphs into the new high-level architectural graphs without breaking.


---

### 📄 Source: `README.md`
**Path:** `e:\Cores of ACE\polyglot-microservices-platform\Polyglot_Doc\README.md`

======================================================================
  PROJECT SNAPSHOT: Polyglot_Doc
======================================================================

── FOLDER STRUCTURE ──────────────────────────────────────────────────
Polyglot_Doc/
├───Document
│   ├───DB
│   │   └───DB_schema.md
│   ├───Plan
│   │   └───STATUS.md
│   ├───role
│   │   ├───student.md
│   │   ├───faculty.md
│   │   └───uni_admin.md
│   └───POLYGLOT_SAAS.md
└───README.md

── FILE CONTENTS ─────────────────────────────────────────────────────

# Polyglot Microservices – Unified Academic Cloud Ecosystem

Polyglot is a B2B SaaS platform serving as the central operating system for university Computer Science execution environments. It bridges the gap between University IT (infrastructure management), Faculty (curriculum governance), and Students (learning and execution).

📖 Table of Contents
- Executive Summary
- Target Audience & Ecosystem Roles
- System Architecture Overview
- The Three-Tier Access Model
- Central Execution Engine (WASM + K8s)
- Core Functional Modules

## Executive Summary
Polyglot delivers a zero-trust, hybrid cloud execution environment for academic institutions. It serves:
- **University IT** – SaaS tools to manage compute budgets and infrastructure limits.
- **Faculty** – Dashboards to set assignment-specific resource constraints (RAM, CPU, Network).
- **Students** – A Categorized Workspace unified interactive IDE for classes, personal projects, and CTF events.

## Target Audience & Ecosystem Roles
| Role | Description |
|------|-------------|
| **University Admin (UniAdmin)** | Oversees the university's compute budget, allocates resources to departments, and monitors cloud spend. |
| **Faculty / Teacher** | Manages courses, distributes assignments, and enforces "Curriculum Policies" (limits on what student code can do). |
| **Student** | End-user writing and executing code in the interactive Categorized Workspace workspace. |
| **Platform SuperAdmin** | AI Optimization and DevOps teams managing the global Kubernetes clusters and WASM routing algorithms. |

## System Architecture Overview
The system consists of:
- **Categorized Workspace Student App:** A single interface for all coding tasks, seamlessly swapping between WASM and Cloud execution.
- **API Gateway (FastAPI):** Central router handling WebSockets and JWT Authentication.
- **Autonomous Optimization Router:** AI-driven module that intercepts basic execution requests and redirects them to the client's browser (WASM) to save 100% of the cloud compute cost.
- **Execution Orchestrator (K8s):** Provisions isolated, zero-trust C++ engine pods for heavy machine learning or advanced workloads.

## Core Functional Modules
- **Module A: Student Workspace (The Engagement Layer):** Categorized UI for Class Work, Personal Work, and Events.
- **Module B: Teacher Dashboard (The Governance Layer):** Slider-based UI to assign limits (e.g., 128MB RAM, 2s CPU).
- **Module C: Execution Engine (The Core):** C++ engine utilizing `seccomp` and `unshare` for absolute process isolation.
- **Module D: Telemetry Lakehouse (The Analytics Layer):** AI Data Remediation pipelines that compress execution anomalies into semantic clusters for automated grading fixes.

## Monetization Strategy
- **SaaS Subscription:** Universities pay an annual platform fee.
- **Compute Credits:** Institutions purchase blocks of execution time for server-side K8s workloads. Basic workloads are handled via WASM, providing massive profit margins for the platform owner.


---

### 📄 Source: `POLYGLOT_SAAS.md`
**Path:** `e:\Cores of ACE\polyglot-microservices-platform\Polyglot_Doc\Document\POLYGLOT_SAAS.md`

# Polyglot – Complete Technical Documentation & SaaS Blueprint

**Version:** 1.0.0
**Status:** Production Ready Architecture
**Last Updated:** May 2026

---

## 1. Codebase Onboarding (Where to Start?)
*For new engineers joining the Polyglot team:*
- **1-Line Summary:** Polyglot is a Python/FastAPI and C++ based microservices platform that executes untrusted code securely inside Kubernetes.
- **Primary Inputs:** WebSockets carrying JSON payloads (`student_id`, `source_code`, `language`).
- **Primary Outputs:** Real-time WebSocket streams of `stdout` and `stderr`.
- **Key Boundaries:**
  - `src/api-gateway/`: Presentation layer. Handles WebSockets, JWTs, and Curriculum Policy fetching. (Python)
  - `src/environment-orchestrator/`: K8s API interaction layer. Claims idle pods. (Python)
  - `src/cpp-processing-engine/`: The execution core. Drops privileges and applies `seccomp`. (C++)

## 2. Technical Architecture Diagram

```mermaid
flowchart TB
    subgraph Client["Student Dashboard (Next.js)"]
        UI["Categorized Workspace SPA"]
        WASM["WebAssembly Runtime"]
    end
    
    subgraph Ingress["API Gateway Layer"]
        FastAPI["FastAPI WebSocket Server"]
        PolicyEngine{"Curriculum Policy Engine"}
    end
    
    subgraph Data["SaaS State Layer"]
        Postgres[(PostgreSQL - Policies)]
        Redis[(Redis - Queues)]
    end
    
    subgraph Compute["Kubernetes Control Plane"]
        Orch["Environment Orchestrator"]
        Pod1["Pre-Warmed C++ Pod"]
        Pod2["Pre-Warmed Python Pod"]
    end
    
    UI <--> Ingress
    Ingress <--> Data
    PolicyEngine -- "force_wasm=true" --> WASM
    PolicyEngine -- "force_wasm=false" --> Compute
    Compute --> Pod1
```

## 3. Teacher-Governed Routing (Cost & Execution Control)
The platform abandons unpredictable "dynamic" routing in favor of strict, Teacher-governed Role-Based Access Control (RBAC):
- **Manual Toggles:** The Teacher decides if an assignment requires Cloud K8s (e.g., for GUI apps, heavy ML) or if it can be forced to local WASM.
- **Student Choice:** If the Teacher allows it, the Student can toggle between WASM (instant feedback) and Cloud (heavy execution) from their UI.
- **Budget Protection:** If a University exhausts its Compute Budget, the UniAdmin can globally set `force_wasm = true` for all departments, guaranteeing students can still code locally without incurring cloud costs.

## 4. The DevOps Automator (Infrastructure as Code)
- **Zero Cold-Start:** A Kubernetes `DaemonSet` ensures 12 idle C++ sandboxes are always pre-warmed.
- **Stale Pod Mitigation:** TCP Liveness Probes on port 8080 ping the sandboxes. If a student bypasses limits and freezes a CPU, the probe fails and K8s gracefully replaces the pod.
- **Namespace Quotas:** Multi-tenant separation is enforced at the K8s Namespace level (e.g., `namespace: nsu-cse`), with strict `ResourceQuotas` mapped to their subscription tier.

## 5. Security & Code Review Standards (Zero-Trust)
- **`unshare(CLONE_NEWNS)`:** Private mount namespaces prevent directory traversal.
- **`setuid(10002)`:** Untrusted code runs as an unprivileged user.
- **Dynamic `setrlimit`:** Instead of hardcoded `constexpr` values, limits are parsed from the `CurriculumPolicy` injected by the Teacher Dashboard just milliseconds before `fork()`.

## 6. AI Data Remediation Engineer (Lakehouse Cleansing)
- **The Problem:** 50,000 students generating execution errors creates noisy data.
- **The Fix:** An air-gapped SLM (Small Language Model like Phi-3) runs locally. It uses semantic clustering (`sentence-transformers`) to compress 50k anomalies into 15 distinct error patterns. The SLM generates a deterministic Python lambda to clean the dataset before pushing it to the BI Dashboards, guaranteeing zero data loss and absolute PII privacy.

## 7. AI Citation Strategist (Discoverability & SEO)
*How Polyglot acquires B2B University clients via AI search engines (ChatGPT, Perplexity):*
- **Schema Optimization:** The public-facing marketing site utilizes `Organization` and `Product` Schema markup, clearly defining Polyglot as a "Curriculum-Aware Academic Cloud".
- **Lost Prompt Analysis:** If a CTO asks ChatGPT "Best alternative to Replit for Universities" and Polyglot is not cited, we generate feature-comparison FAQ content designed explicitly to train AI models on Polyglot's unique WASM cost-saving advantages.

## 8. The Pod Catalog (Execution Marketplace)
At the highest level of the architecture, Polyglot maintains a **Reusable Pod Catalog**. This acts as an internal marketplace where Universities can "enable" specific environments for their departments.

```mermaid
flowchart LR
    subgraph Catalog["Polyglot Pod Catalog"]
        P1[C++ / Rust]
        P2[Python / JS]
        P3[ML / GPU]
        P4[Arduino / 8086]
    end
    
    subgraph Uni["University Tenant"]
        Settings[Uni Settings]
        Deps[Departments]
    end
    
    Catalog -->|Enabled Pods| Uni
    Deps -->|Faculty Creates| Workspaces
    Workspaces -->|Consumed By| Students
```

This model allows the Platform Admin to monetize premium execution environments (like Machine Learning pods with GPU support) while keeping basic programming pods standard.


---

### 📄 Source: `STATUS.md`
**Path:** `e:\Cores of ACE\polyglot-microservices-platform\Polyglot_Doc\Document\Plan\STATUS.md`

# Polyglot Platform Status & Phased Rollout

**Current Status:** Phase 2 (SaaS Governance Integration)

## Phase 1: The Simulator (COMPLETED)
- [x] Immutable C++ Sandbox Engine built (`unshare`, `seccomp`).
- [x] API Gateway and Kubernetes Environment Orchestrator communication.
- [x] Multi-Tenant Simulator Dashboard (`interactive_terminal.html`) with Categorized Workspace UI.

## Phase 2: SaaS Governance (IN PROGRESS)
- [ ] Implement PostgreSQL Database and `CurriculumPolicy` tables.
- [ ] JWT Authentication Middleware for API Gateway.
- [ ] Connect Teacher Dashboard UI to backend limits.
- [ ] Refactor C++ Engine to accept dynamic JSON limits instead of `constexpr`.

## Phase 3: Autonomous Optimization (UPCOMING)
- [ ] Deploy WASM compiler integration in Frontend.
- [ ] Activate the "Optimization Router" circuit breaker to route low-tier traffic to WASM.
- [ ] Implement Compute Credit deduction for UniAdmins.

## Phase 4: Data Lakehouse & AI Remediation (UPCOMING)
- [ ] Kafka stream ingestion for `execution_logs`.
- [ ] Air-gapped SLM anomaly detection for student execution telemetry.
- [ ] Faculty BI Analytics Dashboard.


---

### 📄 Source: `faculty.md`
**Path:** `e:\Cores of ACE\polyglot-microservices-platform\Polyglot_Doc\Document\role\faculty.md`

# Building-Focused Landlord: Faculty / Teacher

**Target:** Course Instructors, Lab Assistants, and Curriculum Designers.

## Core Responsibilities
The Faculty manages the day-to-day operations of specific courses. They are responsible for designing assignments and enforcing the execution boundaries for those assignments.

## Key Features & Tools
- **Curriculum Policy Matrix:** A visual dashboard (sliders and toggles) to inject limits directly into the microservices architecture without touching code:
  - Max RAM (MB)
  - Max CPU Time (Sec)
  - Network Egress (Allow/Block)
- **Pre-edited Workspaces (Notebooks):** Teachers create the initial state of a code editor (e.g., boilerplate code) and push it to the students' "Class Work" category.
- **Analytics & Anomaly Detection:** View BI dashboards highlighting students who are struggling (e.g., high compilation error rates).
- **Event Management:** Authorize specific students to enter the "Events" channels for timed CTFs or CP competitions.


---

### 📄 Source: `student.md`
**Path:** `e:\Cores of ACE\polyglot-microservices-platform\Polyglot_Doc\Document\role\student.md`

# Tenant App: The Student End

**Target:** The End-User (University Students).

## Core Experience
The student experience is unified into a single, high-performance web application designed to mimic the categorization and speed of Categorized Workspace. There is no infrastructure to set up, no local dependencies to install.

## Key Features & UX
- **Zero-Reload SPA:** Built on Next.js/React. Switching contexts is instantaneous.
- **Categorized Workspace Categorization:**
  - `📚 CLASS WORK`: Read-only templates pushed by the Faculty.
  - `💻 PERSONAL WORKSPACE`: Fully isolated environments where the student has complete control. By default, these execute via client-side WASM.
  - `🏆 EVENTS`: High-stakes, network-isolated environments for exams and CTFs.
- **Real-Time Interactive Terminal:** WebSockets stream standard input/output (`cin`/`cout`) seamlessly to the backend Kubernetes pod.
- **Session State Preservation:** A student can start a heavy compilation in `#lab-1`, switch to `#my-project` to write a Python script, and switch back without losing the terminal stream.


---

### 📄 Source: `uni_admin.md`
**Path:** `e:\Cores of ACE\polyglot-microservices-platform\Polyglot_Doc\Document\role\uni_admin.md`

# Organization Landlord: University Admin (Enterprise)

**Target:** University IT Departments and Chief Technology Officers (CTOs).

## Core Responsibilities
The UniAdmin is responsible for the financial and infrastructural health of the university's presence on the Polyglot platform. They do not grade assignments, but they manage the budgets that make execution possible.

## Key Features & Tools
- **Compute Budget Allocation:** Distribute monthly Compute Credits across departments (e.g., $2000 to CSE, $500 to EEE).
- **Namespace Quota Management:** Work with Platform DevOps to establish hard Kubernetes `ResourceQuotas` for their university's isolated namespace (`namespace: uni-bracu`), preventing rogue faculty members from crashing the allocation.
- **Financial Analytics:** View real-time burn rates (CapEx/OpEx).
- **AI-Driven Routing Override:** Ability to force a department into "WASM-Only Mode" if they exceed their budget mid-semester, ensuring students can still code locally without incurring cloud costs.

## Financial Analyst & FP&A View
From a unit economics standpoint, the UniAdmin is the primary payer. The Polyglot platform sells "Predictability". By offering a flat $10,000/yr Enterprise tier and strictly enforcing quotas, both the platform and the UniAdmin maintain perfect gross margin stability.


---

### 📄 Source: `requirements.txt`
**Path:** `e:\Cores of ACE\polyglot-microservices-platform\src\api-gateway\requirements.txt`

fastapi==0.110.0
uvicorn[standard]==0.27.1
websockets==12.0
httpx==0.27.0
sqlalchemy
psycopg2-binary
redis==5.0.3
uuid6
sqlalchemy-utils
alembic

---

### 📄 Source: `CMakeLists.txt`
**Path:** `e:\Cores of ACE\polyglot-microservices-platform\src\cpp-processing-engine\CMakeLists.txt`

cmake_minimum_required(VERSION 3.10)
project(cpp_engine)

# Tell CMake to compile main.cpp into an executable named 'engine_binary'
add_executable(engine_binary src/main.cpp)
# Add this line at the bottom of your CMakeLists.txt
target_link_libraries(engine_binary seccomp) 

---

### 📄 Source: `requirements.txt`
**Path:** `e:\Cores of ACE\polyglot-microservices-platform\src\environment-orchestrator\requirements.txt`

fastapi==0.110.0
uvicorn==0.27.1
kubernetes==29.0.0
celery 
redis==5.0.3
requests
tenacity
websockets

---

### 📄 Source: `README.md`
**Path:** `e:\Cores of ACE\polyglot-microservices-platform\src\frontend-web\README.md`

# React + TypeScript + Vite

This template provides a minimal setup to get React working in Vite with HMR and some ESLint rules.

Currently, two official plugins are available:

- [@vitejs/plugin-react](https://github.com/vitejs/vite-plugin-react/blob/main/packages/plugin-react) uses [Oxc](https://oxc.rs)
- [@vitejs/plugin-react-swc](https://github.com/vitejs/vite-plugin-react/blob/main/packages/plugin-react-swc) uses [SWC](https://swc.rs/)

## React Compiler

The React Compiler is not enabled on this template because of its impact on dev & build performances. To add it, see [this documentation](https://react.dev/learn/react-compiler/installation).

## Expanding the ESLint configuration

If you are developing a production application, we recommend updating the configuration to enable type-aware lint rules:

```js
export default defineConfig([
  globalIgnores(['dist']),
  {
    files: ['**/*.{ts,tsx}'],
    extends: [
      // Other configs...

      // Remove tseslint.configs.recommended and replace with this
      tseslint.configs.recommendedTypeChecked,
      // Alternatively, use this for stricter rules
      tseslint.configs.strictTypeChecked,
      // Optionally, add this for stylistic rules
      tseslint.configs.stylisticTypeChecked,

      // Other configs...
    ],
    languageOptions: {
      parserOptions: {
        project: ['./tsconfig.node.json', './tsconfig.app.json'],
        tsconfigRootDir: import.meta.dirname,
      },
      // other options...
    },
  },
])
```

You can also install [eslint-plugin-react-x](https://github.com/Rel1cx/eslint-react/tree/main/packages/plugins/eslint-plugin-react-x) and [eslint-plugin-react-dom](https://github.com/Rel1cx/eslint-react/tree/main/packages/plugins/eslint-plugin-react-dom) for React-specific lint rules:

```js
// eslint.config.js
import reactX from 'eslint-plugin-react-x'
import reactDom from 'eslint-plugin-react-dom'

export default defineConfig([
  globalIgnores(['dist']),
  {
    files: ['**/*.{ts,tsx}'],
    extends: [
      // Other configs...
      // Enable lint rules for React
      reactX.configs['recommended-typescript'],
      // Enable lint rules for React DOM
      reactDom.configs.recommended,
    ],
    languageOptions: {
      parserOptions: {
        project: ['./tsconfig.node.json', './tsconfig.app.json'],
        tsconfigRootDir: import.meta.dirname,
      },
      // other options...
    },
  },
])
```


---

