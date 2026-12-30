# Polyglot Database Schema (PostgreSQL)

*Designed by: AI Data Remediation Engineer & Backend Architect*

## 1. Organizations (Multi-tenant root)
```sql
CREATE TABLE organizations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name TEXT NOT NULL,
    type TEXT NOT NULL CHECK (type IN ('university', 'bootcamp', 'enterprise')),
    subscription_tier TEXT DEFAULT 'free',
    compute_budget_usd DECIMAL(10,2) DEFAULT 0.00,
    created_at TIMESTAMPTZ DEFAULT NOW()
);
```

## 2. Users & RBAC
```sql
CREATE TABLE users (
    id UUID PRIMARY KEY,
    organization_id UUID REFERENCES organizations(id),
    email TEXT UNIQUE NOT NULL,
    role TEXT NOT NULL CHECK (role IN ('super_admin', 'uni_admin', 'faculty', 'student')),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMPTZ DEFAULT NOW()
);
```

## 3. Curriculum Policies (Teacher Governance)
```sql
CREATE TABLE curriculum_policies (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    course_id TEXT NOT NULL,
    faculty_id UUID REFERENCES users(id),
    max_ram_mb INTEGER DEFAULT 128,
    max_cpu_time_sec INTEGER DEFAULT 5,
    allow_network BOOLEAN DEFAULT FALSE,
    allowed_languages JSONB DEFAULT '["cpp", "python", "java"]',
    force_wasm BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMPTZ DEFAULT NOW()
);
```

## 4. Execution Telemetry (AI Data Remediation Source)
```sql
CREATE TABLE execution_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    student_id UUID REFERENCES users(id),
    policy_id UUID REFERENCES curriculum_policies(id),
    execution_route TEXT CHECK (execution_route IN ('WASM', 'K8S')),
    exit_code INTEGER,
    memory_used_mb DECIMAL(10,2),
    execution_time_ms INTEGER,
    anomaly_flag BOOLEAN DEFAULT FALSE, -- Flagged by Data Remediation SLM
    created_at TIMESTAMPTZ DEFAULT NOW()
);
```

### Note on AI Data Remediation
The `execution_logs` table scales massively (millions of rows daily). The AI Data Remediation Engineer utilizes an air-gapped SLM (Phi-3) to read rows where `anomaly_flag = TRUE` (e.g., impossible memory usage spikes). 
The pipeline uses `sentence-transformers` to cluster anomalous error outputs, allowing the SLM to generate a single deterministic Python lambda to clean the dataset before pushing it to the Silver Lakehouse layer for Faculty BI Dashboards.
