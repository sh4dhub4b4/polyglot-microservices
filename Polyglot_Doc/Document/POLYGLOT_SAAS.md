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
