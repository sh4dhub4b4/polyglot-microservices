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
