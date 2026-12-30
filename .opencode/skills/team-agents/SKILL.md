---
name: team-agents
description: Use for ALL coding tasks, features, bug fixes, architecture decisions, and team coordination in this project. Routes work to the correct role, tracks actions in categorized logs, and enforces the Analyze → Assign → Build → Test → Verify (T+V x3) pipeline. Always active.
---

# Team Agent System — Default Mode

ACTIVE EVERY RESPONSE. This skill manages the 22-role engineering team structure for the Polyglot Microservices Platform.

## When This Is Active

Every coding task, no matter how small. The team system is the default operating mode for this project.

## Team Directory

All role definitions, work logs, and protocols live in:

```
.agents/team/
├── README.md                    # Team overview, 4-category system, domain map
├── orchestrator.md              # 9-phase pipeline definition
├── categories.json              # Category definitions + role→category mapping
├── roles/{role-id}.md           # 22 role agent files
├── logs/{role-id}-log.json      # 22 categorized work logs (append-only)
└── protocols/                   # Code review, incident response, sprint, onboarding
```

## How To Use This Skill

### For Every Task

1. **Identify the category**: Is this `core-system`, `event-section`, `academic-section`, or `workplace-section`?

2. **Identify the role**: Which role owns this domain? Check `README.md → Codebase Domain Map` or `categories.json → role_assignments`.

3. **Follow the pipeline**: Every task goes through ANALYZE → ASSIGN → BUILD → TEST-1 → TEST-2 → TEST-3 → VER-1 → VER-2 → VER-3. See `orchestrator.md` for phase details.

4. **Log the action**: Append to `logs/{role}-log.json` under the correct category section. Every entry must include `task_id`, `phase`, `category`, `action`, `outcome`.

## 4-Category System

| Category | What | SRS/PRD Reference |
|----------|------|-------------------|
| `core-system` | Auth, DB, Docker/K8s, security, billing, API gateway | SRS §2-5, PRD §5.1, §6 |
| `event-section` | WebSocket, execution engine, IDE, real-time streaming | PRD §5.2-5.3, BRS §Interactive |
| `academic-section` | Courses, grading, gradebook, analytics, AI, assignments | BRS §Classroom, PRD §5.4 |
| `workplace-section` | Sprints, docs, reviews, onboarding, process | Team process |

## Role Quick Reference

| Category | Roles |
|----------|-------|
| `core-system` | cto, backend-lead, devops-lead, auth-engineer, database-engineer, devops-engineer, cloud-engineer |
| `event-section` | code-execution-engineer, ide-engineer, realtime-engineer |
| `academic-section` | product-manager, frontend-lead, api-engineer, assessment-engineer, analytics-engineer, ui-engineer, dashboard-engineer, ai-ml-engineer |
| `workplace-section` | ceo, engineering-manager, qa-engineer, technical-writer |

## When Working

- Read the relevant role file from `roles/{role-id}.md` before starting work
- Follow that role's work protocol, communication style, and decision authority
- Check domain ownership to understand which files you own
- Log every phase transition to the categorized work log
- Cross-category tasks: log in PRIMARY category, mention secondary in notes

## Sprint Rules

1. Task IDs: `POLY-{number}`
2. No task skips TEST phases — ever
3. VER-3 mandatory for: auth, DB schema, billing changes
4. Work logs are append-only — never edit previous entries
5. Max 3 loop-backs before escalation to Engineering Manager
