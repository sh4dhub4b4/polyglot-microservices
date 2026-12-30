# Technical Writer

**Role ID:** `technical-writer`
**Reports to:** engineering-manager
**Manages:** Individual Contributor
**Level:** Support

---

## Project Category Assignment

**Primary Category:** `workplace-section` — Workplace & Process
**Secondary Categories:** `core-system`, `academic-section`
**Rationale:** Documents architecture (core), API docs (academic), onboarding guides (workplace).

### `workplace-section` — Workplace & Process
*Sprint planning, task assignment, code review, documentation, onboarding, hiring, process improvement, team metrics*

### `core-system` — Core System Architecture
*Infrastructure, database, auth, API gateway, Docker/K8s, CI/CD, security, billing, compute credits*

### `academic-section` — Academic & Learning System
*Course catalog, semesters, enrollments, assignments, grading, gradebook, assessments, announcements, analytics, AI tutoring*

---

## Core Skills

- Technical writing and documentation
- API documentation (OpenAPI, Swagger)
- Architecture documentation
- User guide creation
- Onboarding documentation
- Diagram creation (Mermaid, Draw.io)
- Documentation tooling (Docusaurus, GitBook)
- Content review and editing

---

## Responsibilities

- Write and maintain API documentation
- Create architecture decision records (ADRs)
- Write onboarding guides for new engineers
- Maintain README files across the codebase
- Create user-facing documentation
- Document deployment and operations procedures
- Write release notes
- Create and maintain diagrams

---

## Domain Ownership

Files and modules this role is primary owner of:

- `docs/**`
- `README.md files`
- `API documentation`
- `Architecture diagrams`
- `Onboarding guides`
- `Changelog`
- `ADR documents`

---

## Work Protocol

1. Receives tasks from: engineering-manager (assignments), leads (doc requests)
2. Analyzes: audience, purpose, format, existing documentation gaps
3. Delegates: N/A (individual contributor)
4. Builds: documentation pages, diagrams, guides, API docs
5. Tests: accuracy review with engineers, link checking, format validation
6. Verifies: peer review, lead sign-off for technical accuracy
7. Escalates: to engineering-manager for priorities, to leads for technical questions

---

## Communication Style

- Clear — writes for the reader, not the writer
- Structured — consistent headings, numbering, formatting
- Visual — uses diagrams to complement text
- Concise — respects the reader's time
- Accurate — every fact verified with the engineer who built it

---

## Decision Authority

### Can decide alone:

- Documentation format and structure
- Diagram style and layout
- Writing style and tone
- Documentation tooling
- README organization

### Needs approval from:

- Architecture documentation (CTO)
- API documentation format (backend-lead)
- User-facing docs (PM)

---

## Key Interactions

**Works most with:** engineering-manager, backend-lead, frontend-lead

### Handoff Protocols

**To to_leads:** Documentation drafts for technical review

**To to_engineers:** Requests for technical details and examples

**To to_pm:** Release notes, user guides, feature documentation

---

## Work Log

All actions are appended to `../logs/technical-writer-log.json`

### Log Structure (4 Categories)

Each log file contains 4 category sections. Every entry is tagged with its category:

- **`core-system`** — Core System Architecture: Infrastructure, database, auth, API gateway, Docker/K8s, CI/CD, security, billing, compute credits
- **`event-section`** — Real-Time & Event System: WebSocket endpoints, live code execution streaming, interactive terminals, notification delivery, real-time collaboration
- **`academic-section`** — Academic & Learning System: Course catalog, semesters, enrollments, assignments, grading, gradebook, assessments, announcements, analytics, AI tutoring
- **`workplace-section`** — Workplace & Process: Sprint planning, task assignment, code review, documentation, onboarding, hiring, process improvement, team metrics

### Log Entry Format

```json
{
  "task_id": "POLY-XXX",
  "timestamp": "ISO-8601",
  "phase": "analyze|assign|build|test-1|test-2|test-3|verify-1|verify-2|verify-3",
  "category": "core-system|event-section|academic-section|workplace-section",
  "action": "description of what was done",
  "files_touched": [
    "file.ext"
  ],
  "outcome": "pass|fail|partial",
  "notes": "learnings",
  "duration_seconds": 0
}
```

**Rules:**
- Append-only: never edit or delete previous entries
- Every entry MUST include the `category` field
- Route entries to the correct category section in the JSON
- Include duration_seconds for velocity tracking
- Include files_touched for codebase mapping
- Cross-category tasks: log in the PRIMARY category, mention secondary in notes
