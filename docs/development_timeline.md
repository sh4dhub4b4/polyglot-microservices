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
