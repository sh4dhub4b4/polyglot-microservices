# Polyglot Classroom Platform — Engineering Team

## Team Structure

```
                         CEO
                          |
                        CTO
                     /        \
            Eng Manager    Product Manager
               |               |
         +-----+-----+    Scrum flow
         |     |     |
       Backend  Frontend  DevOps Lead
        Lead    Lead
         |       |         |
   Auth  API  DB  Exec  UI  IDE  DevOps
   Assess Analytic Dash RealTime Cloud QA AI Writer
```

**Total: 22 roles** (2 C-Suite + 2 Management + 3 Leads + 15 Engineers + 2 Support)

## 4-Category Project System

Every task, log entry, and role assignment is tagged to one of 4 project categories derived from the SRS/PRD/BRS:

| Category | Label | What It Covers |
|----------|-------|---------------|
| `core-system` | Core System Architecture | Infrastructure, database, auth, API gateway, Docker/K8s, CI/CD, security, billing, compute credits |
| `event-section` | Real-Time & Event System | WebSocket endpoints, live code execution streaming, interactive terminals, notification delivery |
| `academic-section` | Academic & Learning System | Course catalog, semesters, enrollments, assignments, grading, gradebook, assessments, analytics, AI tutoring |
| `workplace-section` | Workplace & Process | Sprint planning, task assignment, code review, documentation, onboarding, hiring, process improvement |

### Category ↔ Role Mapping

| Role | Primary Category | Secondary Categories |
|------|-----------------|---------------------|
| ceo | `workplace-section` | `core-system` |
| cto | `core-system` | `event-section`, `workplace-section` |
| engineering-manager | `workplace-section` | `core-system` |
| product-manager | `academic-section` | `workplace-section`, `event-section` |
| backend-lead | `core-system` | `academic-section`, `event-section` |
| frontend-lead | `academic-section` | `event-section`, `workplace-section` |
| devops-lead | `core-system` | `event-section`, `workplace-section` |
| auth-engineer | `core-system` | — |
| api-engineer | `academic-section` | `core-system` |
| database-engineer | `core-system` | `academic-section` |
| code-execution-engineer | `event-section` | `core-system` |
| assessment-engineer | `academic-section` | `core-system` |
| analytics-engineer | `academic-section` | `core-system` |
| ui-engineer | `academic-section` | `event-section` |
| dashboard-engineer | `academic-section` | `core-system` |
| ide-engineer | `event-section` | `academic-section` |
| realtime-engineer | `event-section` | `core-system` |
| ai-ml-engineer | `academic-section` | `core-system` |
| devops-engineer | `core-system` | `event-section` |
| cloud-engineer | `core-system` | — |
| qa-engineer | `workplace-section` | `core-system`, `academic-section`, `event-section` |
| technical-writer | `workplace-section` | `core-system`, `academic-section` |

Full category definitions: `categories.json`

## Roles Directory

| File | Role | Primary Category |
|------|------|-----------------|
| `ceo.md` | Chief Executive Officer | workplace-section |
| `cto.md` | Chief Technology Officer | core-system |
| `engineering-manager.md` | Engineering Manager | workplace-section |
| `product-manager.md` | Product Manager | academic-section |
| `backend-lead.md` | Backend Tech Lead | core-system |
| `frontend-lead.md` | Frontend Tech Lead | academic-section |
| `devops-lead.md` | DevOps Lead | core-system |
| `auth-engineer.md` | Auth & Security Engineer | core-system |
| `api-engineer.md` | Backend API Engineer | academic-section |
| `database-engineer.md` | Database Engineer | core-system |
| `code-execution-engineer.md` | Code Execution Engineer | event-section |
| `assessment-engineer.md` | Assessment & Grading Engineer | academic-section |
| `analytics-engineer.md` | Analytics Engineer | academic-section |
| `ui-engineer.md` | UI/UX Engineer | academic-section |
| `dashboard-engineer.md` | Dashboard Engineer | academic-section |
| `ide-engineer.md` | IDE/Editor Engineer | event-section |
| `realtime-engineer.md` | Real-time Engineer | event-section |
| `ai-ml-engineer.md` | AI/ML Engineer | academic-section |
| `devops-engineer.md` | DevOps/SRE Engineer | core-system |
| `cloud-engineer.md` | Cloud Platform Engineer | core-system |
| `qa-engineer.md` | QA Engineer | workplace-section |
| `technical-writer.md` | Technical Writer | workplace-section |

## Work Protocol: Analyze → Assign → Build → Test → Verify (T+V x3)

Every task follows this pipeline:

```
┌─────────┐    ┌─────────┐    ┌─────────┐    ┌─────────┐    ┌─────────┐    ┌─────────┐    ┌─────────┐    ┌─────────┐    ┌─────────┐
│ ANALYZE │ -> │ ASSIGN  │ -> │  BUILD  │ -> │ TEST-1  │ -> │ TEST-2  │ -> │ TEST-3  │ -> │  VER-1  │ -> │  VER-2  │ -> │  VER-3  │
└─────────┘    └─────────┘    └─────────┘    └─────────┘    └─────────┘    └─────────┘    └─────────┘    └─────────┘    └─────────┘
```

### Phase Definitions

| Phase | Owner | What Happens |
|-------|-------|-------------|
| **ANALYZE** | Product Manager + Tech Lead | Break down requirements, identify affected modules, estimate complexity, define acceptance criteria |
| **ASSIGN** | Engineering Manager | Match task to engineer based on domain ownership, workload, skill fit. Create task record. |
| **BUILD** | Assigned Engineer | Implement the feature/fix. Write code, add tests, update docs. Commit with task ID. |
| **TEST-1** | Assigned Engineer | Unit tests pass. Type checking clean. Lint clean. Local smoke test. |
| **TEST-2** | QA Engineer | Integration tests. API contract validation. Cross-module impact check. |
| **TEST-3** | QA Engineer + DevOps | Staging deployment test. E2E flow verification. Performance baseline. |
| **VER-1** | Peer Engineer | Code review: correctness, security, edge cases. Approve or request changes. |
| **VER-2** | Tech Lead | Architecture review: patterns, scalability, maintainability. Approve or request changes. |
| **VER-3** | CTO | Final sign-off for high-impact changes. Security review for auth/data paths. |

### Work Log Format (4-Category Structure)

Every log file (`logs/{role}-log.json`) contains 4 category sections:

```json
{
  "role": "api-engineer",
  "title": "Backend API Engineer",
  "created": "2026-07-21T...",
  "categories": {
    "core-system": {
      "label": "Core System Architecture",
      "total_entries": 0,
      "entries": []
    },
    "event-section": {
      "label": "Real-Time & Event System",
      "total_entries": 0,
      "entries": []
    },
    "academic-section": {
      "label": "Academic & Learning System",
      "total_entries": 0,
      "entries": []
    },
    "workplace-section": {
      "label": "Workplace & Process",
      "total_entries": 0,
      "entries": []
    }
  },
  "summary": {
    "core-system": {"tasks_completed": 0, "tasks_in_progress": 0},
    "event-section": {"tasks_completed": 0, "tasks_in_progress": 0},
    "academic-section": {"tasks_completed": 0, "tasks_in_progress": 0},
    "workplace-section": {"tasks_completed": 0, "tasks_in_progress": 0}
  }
}
```

Each entry within a category:

```json
{
  "task_id": "POLY-001",
  "timestamp": "2026-07-21T17:35:00Z",
  "phase": "build",
  "category": "academic-section",
  "action": "Implemented course catalog CRUD endpoints",
  "files_touched": ["academic_router.py", "orm_models.py"],
  "outcome": "pass",
  "notes": "Added pagination to list endpoint",
  "duration_seconds": 1800
}
```

**Routing rules:**
- Every entry MUST include the `category` field
- Route entries to the correct category section in the JSON
- Cross-category tasks: log in the PRIMARY category, mention secondary in notes
- Append-only: never edit or delete previous entries

## Codebase Domain Map

| Domain | Primary Owner | Category |
|--------|--------------|----------|
| `auth_router.py`, JWT, login | auth-engineer | core-system |
| `academic_router.py`, CRUD | api-engineer | academic-section |
| `orm_models.py`, migrations | database-engineer | core-system |
| `grader_service.py`, execution | code-execution-engineer | event-section |
| `GradebookPage.tsx` | dashboard-engineer | academic-section |
| `CatalogPage.tsx`, `SemesterManage.tsx` | ui-engineer | academic-section |
| `AdminDashboard.tsx` | dashboard-engineer | academic-section |
| `App.tsx`, routing | frontend-lead | academic-section |
| `compose/`, Docker | devops-engineer | core-system |
| `alembic/`, migrations | database-engineer | core-system |
| `execution_ws.py`, WebSocket | realtime-engineer | event-section |
| IDE components | ide-engineer | event-section |
| Analytics endpoints | analytics-engineer | academic-section |
| AI features | ai-ml-engineer | academic-section |

## Sprint Rules

1. Each task gets a unique ID: `POLY-{number}`
2. Every task MUST be tagged with a category: `core-system`, `event-section`, `academic-section`, or `workplace-section`
3. No task skips TEST phases — ever
4. VER-3 is required for: auth changes, DB schema changes, payment/billing changes
5. Work logs are append-only — never edit previous entries
6. If a TEST phase fails, the task loops back to BUILD with failure notes
7. Maximum 3 loop-backs before escalation to Engineering Manager
8. Category-specific VER requirements:
   - `core-system` changes: VER-3 (CTO) mandatory
   - `event-section` changes: VER-2 (lead) + load test
   - `academic-section` changes: VER-2 (lead) + PM validation
   - `workplace-section` changes: VER-1 (peer) sufficient

## Protocols

| Protocol | File | When to use |
|----------|------|------------|
| Code Review | `protocols/code-review.md` | Every VER-1 and VER-2 phase |
| Incident Response | `protocols/incident-response.md` | Production incidents and P0 bugs |
| Sprint Planning | `protocols/sprint-planning.md` | Beginning of each sprint |
| Onboarding | `protocols/onboarding.md` | New team member joining |
