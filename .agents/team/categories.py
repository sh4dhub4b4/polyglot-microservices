"""
4-Category Work Log System for Polyglot Platform Team

Categories derived from SRS/PRD/BRS:
  core-system      — Architecture, DB, auth, infra, Docker/K8s, CI/CD, security, billing
  event-section    — WebSocket, real-time execution, live streaming, notifications, IDE
  academic-section — Courses, semesters, enrollments, grading, gradebook, assessments, analytics
  workplace-section — Team mgmt, sprint planning, code review, docs, onboarding, process
"""
import json, os, datetime

TIMESTAMP = datetime.datetime.utcnow().isoformat() + "Z"

# ============================================================
# CATEGORY DEFINITIONS
# ============================================================
CATEGORIES = {
    "core-system": {
        "label": "Core System Architecture",
        "description": "Infrastructure, database, auth, API gateway, Docker/K8s, CI/CD, security, billing, compute credits",
        "srs_sections": ["2. System Architecture", "3. Interface Requirements", "4. Security Requirements", "5. Performance & Scalability"],
        "prd_sections": ["5.1 Multi-Tenancy & Auth", "6. Non-Functional Requirements"],
        "brs_sections": ["Zero-Trust Security", "Massive Scalability", "Cost-Effective Operations"],
        "codebase_domains": [
            "src/api-gateway/src/infrastructure/",
            "src/api-gateway/src/presentation/auth_router.py",
            "compose/",
            "Dockerfile",
            ".github/workflows/",
            "src/cpp-processing-engine/",
            "src/environment-orchestrator/",
            "alembic/"
        ]
    },
    "event-section": {
        "label": "Real-Time & Event System",
        "description": "WebSocket endpoints, live code execution streaming, interactive terminals, notification delivery, real-time collaboration",
        "srs_sections": ["3. Interface Requirements (WebSocket)"],
        "prd_sections": ["5.2 Interactive Coding Workspace", "5.3 Code Execution Engine"],
        "brs_sections": ["Interactive Code Execution", "Dynamic Environment Provisioning"],
        "codebase_domains": [
            "src/api-gateway/src/presentation/execution_ws.py",
            "src/api-gateway/src/use_cases/grader_service.py",
            "src/frontend-web/src/components/ide/",
            "xterm.js integration",
            "WebSocket client/server",
            "Monaco Editor integration"
        ]
    },
    "academic-section": {
        "label": "Academic & Learning System",
        "description": "Course catalog, semesters, enrollments, assignments, grading, gradebook, assessments, announcements, analytics, AI tutoring",
        "srs_sections": ["Classroom Management"],
        "prd_sections": ["5.4 Analytics & Progress Tracking"],
        "brs_sections": ["Classroom Management", "Universal Curriculum Support"],
        "codebase_domains": [
            "src/api-gateway/src/presentation/academic_router.py",
            "src/api-gateway/src/presentation/teacher_router.py",
            "src/api-gateway/src/presentation/routers.py",
            "src/api-gateway/src/infrastructure/orm_models.py (academic models)",
            "src/frontend-web/src/pages/CatalogPage.tsx",
            "src/frontend-web/src/pages/SemesterManage.tsx",
            "src/frontend-web/src/pages/GradebookPage.tsx",
            "src/frontend-web/src/pages/AdminDashboard.tsx",
            "Assessment engine",
            "Gradebook aggregation",
            "Analytics endpoints"
        ]
    },
    "workplace-section": {
        "label": "Workplace & Process",
        "description": "Sprint planning, task assignment, code review, documentation, onboarding, hiring, process improvement, team metrics",
        "srs_sections": [],
        "prd_sections": [],
        "brs_sections": [],
        "codebase_domains": [
            ".agents/team/",
            "docs/",
            "README.md files",
            "Sprint board",
            "Work logs",
            "Architecture Decision Records",
            "Onboarding guides"
        ]
    }
}

# ============================================================
# ROLE → CATEGORY MAPPING
# ============================================================
ROLE_CATEGORIES = {
    "ceo": {
        "primary": "workplace-section",
        "secondary": ["core-system"],
        "rationale": "Sets company strategy, approves budgets for infra and team. Reviews core architecture decisions via CTO."
    },
    "cto": {
        "primary": "core-system",
        "secondary": ["event-section", "workplace-section"],
        "rationale": "Owns architecture, security, and tech stack. Reviews WebSocket/execution design. Mentors leads (workplace)."
    },
    "engineering-manager": {
        "primary": "workplace-section",
        "secondary": ["core-system"],
        "rationale": "Runs sprints, assigns tasks, tracks velocity. Coordinates infra needs with devops-lead."
    },
    "product-manager": {
        "primary": "academic-section",
        "secondary": ["workplace-section", "event-section"],
        "rationale": "Defines feature specs for academic modules. Manages roadmap (workplace). Coordinates IDE/real-time features."
    },
    "backend-lead": {
        "primary": "core-system",
        "secondary": ["academic-section", "event-section"],
        "rationale": "Owns API architecture and backend patterns. Reviews academic router code. Coordinates WebSocket endpoint design."
    },
    "frontend-lead": {
        "primary": "academic-section",
        "secondary": ["event-section", "workplace-section"],
        "rationale": "Owns React architecture for academic pages. Reviews IDE/editor components. Mentors frontend team."
    },
    "devops-lead": {
        "primary": "core-system",
        "secondary": ["event-section", "workplace-section"],
        "rationale": "Owns CI/CD, Docker, K8s. Monitors WebSocket scaling. Manages deployment processes."
    },
    "auth-engineer": {
        "primary": "core-system",
        "secondary": [],
        "rationale": "100% core-system: JWT, RBAC, MFA, OWASP, CORS, security middleware. Auth is foundational infrastructure."
    },
    "api-engineer": {
        "primary": "academic-section",
        "secondary": ["core-system"],
        "rationale": "Builds academic CRUD endpoints. Implements API patterns that other modules follow."
    },
    "database-engineer": {
        "primary": "core-system",
        "secondary": ["academic-section"],
        "rationale": "Owns schema design, migrations, queries. Academic models are a major part of the schema."
    },
    "code-execution-engineer": {
        "primary": "event-section",
        "secondary": ["core-system"],
        "rationale": "Builds the execution engine (Docker sandbox, WASM). Core infra for real-time code execution."
    },
    "assessment-engineer": {
        "primary": "academic-section",
        "secondary": ["core-system"],
        "rationale": "Builds quiz/exam engine, gradebook, grading logic. Uses core DB schema for assessment tables."
    },
    "analytics-engineer": {
        "primary": "academic-section",
        "secondary": ["core-system"],
        "rationale": "Builds analytics dashboards and reporting. Depends on core DB aggregation queries."
    },
    "ui-engineer": {
        "primary": "academic-section",
        "secondary": ["event-section"],
        "rationale": "Builds React components for academic pages. Some components used in IDE/event UI."
    },
    "dashboard-engineer": {
        "primary": "academic-section",
        "secondary": ["core-system"],
        "rationale": "Builds teacher/student/admin dashboards. Integrates with analytics APIs (core)."
    },
    "ide-engineer": {
        "primary": "event-section",
        "secondary": ["academic-section"],
        "rationale": "Builds Monaco editor, terminal, live output streaming. Used in academic coding assignments."
    },
    "realtime-engineer": {
        "primary": "event-section",
        "secondary": ["core-system"],
        "rationale": "WebSocket endpoints, live streaming, notification delivery. Uses core infra for connection management."
    },
    "ai-ml-engineer": {
        "primary": "academic-section",
        "secondary": ["core-system"],
        "rationale": "AI tutor, code similarity, recommendations. Integrates with core grading pipeline."
    },
    "devops-engineer": {
        "primary": "core-system",
        "secondary": ["event-section"],
        "rationale": "Docker configs, CI/CD, monitoring. Monitors WebSocket and execution engine health."
    },
    "cloud-engineer": {
        "primary": "core-system",
        "secondary": [],
        "rationale": "100% core-system: cloud infra, CDN, storage, SSL, DNS, cost optimization."
    },
    "qa-engineer": {
        "primary": "workplace-section",
        "secondary": ["core-system", "academic-section", "event-section"],
        "rationale": "Tests across all sections. Process owner for test strategy. Primary workplace role."
    },
    "technical-writer": {
        "primary": "workplace-section",
        "secondary": ["core-system", "academic-section"],
        "rationale": "Documents architecture (core), API docs (academic), onboarding guides (workplace)."
    }
}

def make_empty_log(role_id, role_title, categories):
    """Create a log file with 4 category sections."""
    cat_data = {}
    for cat_key in categories:
        cat_data[cat_key] = {
            "label": CATEGORIES[cat_key]["label"],
            "total_entries": 0,
            "entries": []
        }
    return {
        "role": role_id,
        "title": role_title,
        "created": TIMESTAMP,
        "categories": cat_data,
        "summary": {
            "core-system": {"tasks_completed": 0, "tasks_in_progress": 0},
            "event-section": {"tasks_completed": 0, "tasks_in_progress": 0},
            "academic-section": {"tasks_completed": 0, "tasks_in_progress": 0},
            "workplace-section": {"tasks_completed": 0, "tasks_in_progress": 0}
        }
    }

def make_log_entry(task_id, phase, category, action, files=None, outcome="pass", notes="", duration=0):
    """Create a single log entry for a specific category."""
    return {
        "task_id": task_id,
        "timestamp": datetime.datetime.utcnow().isoformat() + "Z",
        "phase": phase,
        "category": category,
        "action": action,
        "files_touched": files or [],
        "outcome": outcome,
        "notes": notes,
        "duration_seconds": duration
    }

# ============================================================
# ROLE FILE GENERATOR (updated with category section)
# ============================================================
def generate_role_file(role_data, cat_mapping):
    lines = []
    r = role_data
    cm = cat_mapping

    lines.append(f"# {r['title']}")
    lines.append("")
    lines.append(f"**Role ID:** `{r['id']}`")
    lines.append(f"**Reports to:** {r['reports_to'] or 'Board of Directors'}")
    lines.append(f"**Manages:** {', '.join(r['manages']) if r['manages'] else 'Individual Contributor'}")
    lines.append(f"**Level:** {r['level']}")
    lines.append("")
    lines.append("---")
    lines.append("")

    # Category assignment
    lines.append("## Project Category Assignment")
    lines.append("")
    lines.append(f"**Primary Category:** `{cm['primary']}` — {CATEGORIES[cm['primary']]['label']}")
    if cm['secondary']:
        lines.append(f"**Secondary Categories:** {', '.join(f'`{c}`' for c in cm['secondary'])}")
    lines.append(f"**Rationale:** {cm['rationale']}")
    lines.append("")

    # Category reference
    for cat_key in [cm['primary']] + cm['secondary']:
        cat = CATEGORIES[cat_key]
        lines.append(f"### `{cat_key}` — {cat['label']}")
        lines.append(f"*{cat['description']}*")
        lines.append("")

    lines.append("---")
    lines.append("")

    # Skills
    lines.append("## Core Skills")
    lines.append("")
    for s in r["skills"]:
        lines.append(f"- {s}")
    lines.append("")
    lines.append("---")
    lines.append("")

    # Responsibilities
    lines.append("## Responsibilities")
    lines.append("")
    for resp in r["responsibilities"]:
        lines.append(f"- {resp}")
    lines.append("")
    lines.append("---")
    lines.append("")

    # Domain ownership
    lines.append("## Domain Ownership")
    lines.append("")
    lines.append("Files and modules this role is primary owner of:")
    lines.append("")
    for d in r["domain"]:
        lines.append(f"- `{d}`")
    lines.append("")
    lines.append("---")
    lines.append("")

    # Work protocol
    lines.append("## Work Protocol")
    lines.append("")
    lines.append(r["work_protocol"].strip())
    lines.append("")
    lines.append("---")
    lines.append("")

    # Communication style
    lines.append("## Communication Style")
    lines.append("")
    lines.append(r["communication_style"].strip())
    lines.append("")
    lines.append("---")
    lines.append("")

    # Decision authority
    lines.append("## Decision Authority")
    lines.append("")
    lines.append("### Can decide alone:")
    lines.append("")
    for d in r["decision_authority"]["alone"]:
        lines.append(f"- {d}")
    lines.append("")
    lines.append("### Needs approval from:")
    lines.append("")
    for d in r["decision_authority"]["needs_approval"]:
        lines.append(f"- {d}")
    lines.append("")
    lines.append("---")
    lines.append("")

    # Key interactions
    lines.append("## Key Interactions")
    lines.append("")
    lines.append(f"**Works most with:** {', '.join(r['interactions']['most_with'])}")
    lines.append("")
    lines.append("### Handoff Protocols")
    lines.append("")
    for target, desc in r["interactions"]["handoff_protocols"].items():
        lines.append(f"**To {target}:** {desc}")
        lines.append("")
    lines.append("---")
    lines.append("")

    # Work log section
    lines.append("## Work Log")
    lines.append("")
    lines.append(f"All actions are appended to `../logs/{r['id']}-log.json`")
    lines.append("")
    lines.append("### Log Structure (4 Categories)")
    lines.append("")
    lines.append("Each log file contains 4 category sections. Every entry is tagged with its category:")
    lines.append("")
    for cat_key, cat in CATEGORIES.items():
        lines.append(f"- **`{cat_key}`** — {cat['label']}: {cat['description']}")
    lines.append("")
    lines.append("### Log Entry Format")
    lines.append("")
    lines.append("```json")
    lines.append(json.dumps({
        "task_id": "POLY-XXX",
        "timestamp": "ISO-8601",
        "phase": "analyze|assign|build|test-1|test-2|test-3|verify-1|verify-2|verify-3",
        "category": "core-system|event-section|academic-section|workplace-section",
        "action": "description of what was done",
        "files_touched": ["file.ext"],
        "outcome": "pass|fail|partial",
        "notes": "learnings",
        "duration_seconds": 0
    }, indent=2))
    lines.append("```")
    lines.append("")
    lines.append("**Rules:**")
    lines.append("- Append-only: never edit or delete previous entries")
    lines.append("- Every entry MUST include the `category` field")
    lines.append("- Route entries to the correct category section in the JSON")
    lines.append("- Include duration_seconds for velocity tracking")
    lines.append("- Include files_touched for codebase mapping")
    lines.append("- Cross-category tasks: log in the PRIMARY category, mention secondary in notes")
    lines.append("")
    return "\n".join(lines)


# ============================================================
# MAIN GENERATION
# ============================================================
if __name__ == "__main__":
    ROLES_DIR = os.path.join(os.path.dirname(__file__), "roles")
    LOGS_DIR = os.path.join(os.path.dirname(__file__), "logs")
    os.makedirs(ROLES_DIR, exist_ok=True)
    os.makedirs(LOGS_DIR, exist_ok=True)

    # Import the role definitions from generate_roles.py
    # We need to read the ROLES list from the existing generator
    # For now, generate from ROLE_CATEGORIES keys
    ROLE_IDS = list(ROLE_CATEGORIES.keys())

    # Role data (condensed — only what's needed for file generation)
    # We'll read the full data from the existing generate_roles.py ROLES list
    import sys
    sys.path.insert(0, os.path.dirname(__file__))

    # Read the existing ROLES from generate_roles.py
    exec_globals = {"__file__": os.path.join(os.path.dirname(os.path.abspath(__file__)), "generate_roles.py")}
    with open(os.path.join(os.path.dirname(__file__), "generate_roles.py"), "r", encoding="utf-8") as f:
        content = f.read()
    exec(compile(content, "generate_roles.py", "exec"), exec_globals)
    EXISTING_ROLES = exec_globals["ROLES"]

    # Build lookup
    roles_by_id = {r["id"]: r for r in EXISTING_ROLES}

    # Generate role files with category info
    for role_id in ROLE_IDS:
        if role_id not in roles_by_id:
            print(f"[SKIP] {role_id} — not found in generate_roles.py ROLES")
            continue

        role_data = roles_by_id[role_id]
        cat_mapping = ROLE_CATEGORIES[role_id]

        # Generate role .md file
        role_path = os.path.join(ROLES_DIR, f"{role_id}.md")
        with open(role_path, "w", encoding="utf-8") as f:
            f.write(generate_role_file(role_data, cat_mapping))
        print(f"[OK] roles/{role_id}.md")

        # Generate categorized log .json file
        log_data = make_empty_log(role_id, role_data["title"], CATEGORIES.keys())
        log_path = os.path.join(LOGS_DIR, f"{role_id}-log.json")
        with open(log_path, "w", encoding="utf-8") as f:
            json.dump(log_data, f, indent=2)
            f.write("\n")
        print(f"[OK] logs/{role_id}-log.json")

    # Generate categories.json reference file
    cats_path = os.path.join(os.path.dirname(__file__), "categories.json")
    with open(cats_path, "w", encoding="utf-8") as f:
        json.dump({
            "categories": CATEGORIES,
            "role_assignments": ROLE_CATEGORIES
        }, f, indent=2)
        f.write("\n")
    print(f"\n[OK] categories.json")

    print(f"\nGenerated {len(ROLE_IDS)} role files + {len(ROLE_IDS)} log files + categories.json")
