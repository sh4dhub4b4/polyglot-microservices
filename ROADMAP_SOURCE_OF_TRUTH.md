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
