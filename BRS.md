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
