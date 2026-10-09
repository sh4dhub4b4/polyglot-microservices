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
