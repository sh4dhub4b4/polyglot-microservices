# E2E Test Suite Infrastructure & Architecture

**Project:** Polyglot Microservices Platform (Ace 2.0 / Academic Cloud)  
**Location:** `tests/e2e/`  
**Test Framework:** Python `pytest` + `httpx` (ASGI Transport & Network) + SQLite Direct Inspection  
**Integrity Mode:** Development / Local Emulation (`USE_LOCAL_DB=true`)

---

## 1. Test Architecture Overview

The Polyglot Microservices Platform E2E test harness provides comprehensive, requirement-driven, opaque-box validation of the platform across all 3 core pillars (Academic Classroom Hub, Dev Code-Workspace, Arena & Competitions) and local emulation services.

```
+---------------------------------------------------------------------------------------+
|                                    Pytest Test Runner                                 |
+---------------------------------------------------------------------------------------+
|  Tier 1: Feature Coverage (>=5 tests per core feature)                                |
|  Tier 2: Boundary & Corner Cases (empty, limits, invalid flags, timeouts)             |
|  Tier 3: Cross-Feature Combinations (pairwise interactions: auth->course->exam->grade)|
|  Tier 4: Real-World Application Scenarios (full end-to-end user workflows)            |
+---------------------------------------------------------------------------------------+
                                          |
                                          v
+---------------------------------------------------------------------------------------+
|                                  Test Fixtures & Client Layer                         |
|  tests/e2e/conftest.py                                                                |
|  - SyncGatewayClient: In-process ASGI & live HTTP gateway communication               |
|  - Auth Helpers: Pre-seeded Admin, Faculty, and Student JWT tokens                    |
|  - Database Inspector: Direct SQLite table queries & seed data verification           |
|  - Frontend Dist Inspector: Validates Vite React bundle, index.html, and assets       |
+---------------------------------------------------------------------------------------+
            |                                           |
            v                                           v
+-----------------------------+             +-----------------------------+
|     FastAPI API Gateway     |             |       Local SQLite DB       |
|  src/api-gateway/src/       |             |  platform_local.db          |
|  - Academic / Gradebook     |             |  - 18 core relational tables|
|  - Proctored Exams          |             |  - PostgREST JSON emulation |
|  - Arena / CTF / Scoreboard |             |  - Zero-cloud offline mode  |
|  - Dev Workspace WS/Runner  |             +-----------------------------+
+-----------------------------+
```

---

## 2. Test Tiers & Coverage Matrix

| Tier | File | Scope | Target Count |
|------|------|-------|--------------|
| **Tier 1** | `tests/e2e/test_tier1_features.py` | Core feature happy paths (Auth, Courses, Modules, Auto-Grader, Metrics, Exams, Materials, Workspace, Arena, Seed Data, Frontend Dist) | >= 5 tests per feature (55+ tests) |
| **Tier 2** | `tests/e2e/test_tier2_boundaries.py` | Boundary, empty inputs, edge conditions, invalid flags (`ACE{...}`), timeout handling, role violations | >= 5 tests per area (30+ tests) |
| **Tier 3** | `tests/e2e/test_tier3_combinations.py` | Pairwise cross-feature interactions: Auth -> Courses -> Exams -> Gradebook -> Arena -> Billing | 7 pairwise suites (14+ tests) |
| **Tier 4** | `tests/e2e/test_tier4_scenarios.py` | Real-world application scenarios: Full semester lifecycle, proctored midterm, CTF tournament, Cloud IDE journey, live seminar | 5 full workflows (10+ tests) |

---

## 3. Test Runner Invocations

### Run Full E2E Test Suite (All Tiers)
```bash
pytest tests/e2e/test_tier1_features.py tests/e2e/test_tier2_boundaries.py tests/e2e/test_tier3_combinations.py tests/e2e/test_tier4_scenarios.py -v
```

### Run by Specific Tier
```bash
# Tier 1: Feature Coverage
pytest tests/e2e/test_tier1_features.py -v

# Tier 2: Boundary & Corner Cases
pytest tests/e2e/test_tier2_boundaries.py -v

# Tier 3: Cross-Feature Combinations
pytest tests/e2e/test_tier3_combinations.py -v

# Tier 4: Real-World Scenarios
pytest tests/e2e/test_tier4_scenarios.py -v
```

### Run by Pytest Marker
```bash
pytest tests/e2e/ -m tier1 -v
pytest tests/e2e/ -m tier2 -v
pytest tests/e2e/ -m tier3 -v
pytest tests/e2e/ -m tier4 -v
```

### Execution Options
- `-v`: Verbose test reporting with individual test case results.
- `--tb=short`: Short tracebacks on failures for quick defect triage.
- `-s`: Show stdout printouts and execution metrics.

---

## 4. Key Fixtures and Capabilities

- **`api_client`**: A high-performance synchronous test client wrapping FastAPI's ASGI app via `httpx.AsyncClient` with zero external daemon requirements. If `GATEWAY_URL` is set, dynamically switches to live network requests.
- **`auth_headers`**: Provides authenticated HTTP headers (`{"Authorization": "Bearer <token>"}`) for:
  - University Admin (`admin_headers`)
  - Faculty (`faculty_headers`)
  - Student (`student_headers`)
- **`db_client`**: Direct access to `LocalSupabaseClient` for asserting SQLite table rows, record counts, and JSON fields in `platform_local.db`.
- **`dist_path`**: Validates the production bundle in `src/frontend-web/dist`, ensuring `index.html` and compiled assets exist and conform to acceptance criteria.

---

## 5. Escalation & Quality Gate Protocol

When tests execute:
1. **Test Defect**: If a test contains invalid assumptions or syntax errors, the Test Writer resolves the test defect.
2. **Implementation Defect**: If a test fails because the backend or database deviates from `PROJECT.md` or `ORIGINAL_REQUEST.md` (e.g., missing endpoint, metric calculation omitted, unhandled exception), the issue is escalated to the implementing worker with reproduction steps.
