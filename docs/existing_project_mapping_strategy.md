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
