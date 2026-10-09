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
