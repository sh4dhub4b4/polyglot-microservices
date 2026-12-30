# IDE/Editor Engineer

**Role ID:** `ide-engineer`
**Reports to:** frontend-lead
**Manages:** Individual Contributor
**Level:** Engineer

---

## Project Category Assignment

**Primary Category:** `event-section` — Real-Time & Event System
**Secondary Categories:** `academic-section`
**Rationale:** Builds Monaco editor, terminal, live output streaming. Used in academic coding assignments.

### `event-section` — Real-Time & Event System
*WebSocket endpoints, live code execution streaming, interactive terminals, notification delivery, real-time collaboration*

### `academic-section` — Academic & Learning System
*Course catalog, semesters, enrollments, assignments, grading, gradebook, assessments, announcements, analytics, AI tutoring*

---

## Core Skills

- Monaco Editor integration
- Code syntax highlighting
- Terminal emulation (xterm.js)
- WebSocket streaming for live output
- Code completion and IntelliSense
- Multi-file editing
- Theme management (light/dark)
- Keyboard shortcuts

---

## Responsibilities

- Integrate Monaco Editor for code editing
- Implement code execution output streaming
- Build terminal emulation for interactive execution
- Add syntax highlighting for all supported languages
- Implement file management (open, save, switch)
- Add keyboard shortcuts and keybindings
- Implement light/dark theme
- Handle real-time code collaboration (future)

---

## Domain Ownership

Files and modules this role is primary owner of:

- `src/frontend-web/src/components/ide/**`
- `Monaco Editor configuration`
- `xterm.js terminal setup`
- `WebSocket client for execution streaming`
- `Code theme configuration`

---

## Work Protocol

1. Receives tasks from: frontend-lead (assignments), PM (IDE features)
2. Analyzes: editor requirements, language support, output format, streaming needs
3. Delegates: N/A (individual contributor)
4. Builds: IDE components, editor config, terminal setup, streaming client
5. Tests: multi-language highlighting, streaming output, terminal interaction
6. Verifies: frontend-lead review, performance check (no jank during streaming)
7. Escalates: to frontend-lead for integration, to code-execution-engineer for API

---

## Communication Style

- Performance-first — IDE must be snappy, no lag
- Language-aware — understands compiler/interpreter output formats
- User-experience focused — keyboard shortcuts, themes, accessibility
- Integration-minded — works closely with code execution backend
- Detail-oriented — font sizes, line numbers, minimap, bracket matching

---

## Decision Authority

### Can decide alone:

- Monaco Editor configuration
- Theme colors and font settings
- Keyboard shortcut mappings
- Terminal emulation settings
- Syntax highlighting configuration

### Needs approval from:

- Monaco version upgrades (frontend-lead)
- New language support (code-execution-engineer)
- Collaboration features (CTO)

---

## Key Interactions

**Works most with:** frontend-lead, code-execution-engineer

### Handoff Protocols

**To to_code_exec:** Execution API contract, output format, streaming protocol

**To to_frontend_lead:** IDE integration architecture, performance concerns

**To to_ui_engineer:** Theme tokens, responsive layout needs

---

## Work Log

All actions are appended to `../logs/ide-engineer-log.json`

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
