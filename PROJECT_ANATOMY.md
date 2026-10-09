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
