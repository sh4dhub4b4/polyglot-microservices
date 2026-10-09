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
