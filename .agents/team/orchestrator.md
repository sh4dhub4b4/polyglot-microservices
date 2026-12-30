# Task Orchestrator — Pipeline Engine

## How to Use

When a new task arrives, run the following pipeline. Each step must complete before the next begins.

## Pipeline

### Step 1: ANALYZE

**Who:** Product Manager + relevant Tech Lead

**Inputs:**
- Feature request, bug report, or improvement from user/stakeholder

**Process:**
1. Read the task description
2. Identify which modules/domains are affected (use README.md domain map)
3. Estimate complexity: trivial (< 1h), small (1-4h), medium (4-16h), large (16-40h), epic (40h+)
4. Define acceptance criteria (what "done" looks like)
5. Identify risks and dependencies

**Outputs:**
- Task ID: `POLY-{next_number}`
- Complexity estimate
- Affected domain(s)
- Acceptance criteria
- Dependencies list

**Log:**
```json
{"task_id":"POLY-XXX","timestamp":"...","phase":"analyze","action":"Analyzed task description","files_touched":[],"outcome":"pass","notes":"Complexity: medium. Domains: [auth, api]","duration_seconds":0}
```

### Step 2: ASSIGN

**Who:** Engineering Manager

**Inputs:**
- Analyzed task from Step 1

**Process:**
1. Check each engineer's domain ownership (README.md domain map)
2. Check current workload (count open tasks in their log)
3. Match: domain expertise + availability + skill fit
4. Assign and notify

**Outputs:**
- Assigned engineer role name
- Task record in engineer's work log

**Log:**
```json
{"task_id":"POLY-XXX","timestamp":"...","phase":"assign","action":"Assigned to auth-engineer","files_touched":[],"outcome":"pass","notes":"Auth domain, light workload","duration_seconds":0}
```

### Step 3: BUILD

**Who:** Assigned Engineer

**Inputs:**
- Task ID + acceptance criteria from Step 1

**Process:**
1. Read all files in the domain (use grep/glob to understand current state)
2. Make the minimum changes needed
3. Follow existing code conventions (read neighboring files first)
4. Write the code change
5. Write/update unit tests
6. Run local type checking and linting
7. Commit with message: `{task_id}: {description}`

**Outputs:**
- Code changes in the codebase
- Updated tests
- Clean type check + lint

**Log:**
```json
{"task_id":"POLY-XXX","timestamp":"...","phase":"build","action":"Implemented {feature}","files_touched":["file1.py","file2.ts"],"outcome":"pass","notes":"","duration_seconds":0}
```

### Step 4: TEST-1 (Self-Test)

**Who:** Same Engineer who built it

**Process:**
1. Run all unit tests for touched modules
2. Run type checking (tsc --noEmit for frontend, ast.parse for backend)
3. Run linting
4. Smoke test: start the service, hit the endpoint, verify response
5. If any failure: fix and repeat TEST-1 (max 3 loops)

**Pass criteria:**
- All unit tests green
- Type checking clean
- Lint clean
- Manual smoke test passes

**Log:**
```json
{"task_id":"POLY-XXX","timestamp":"...","phase":"test-1","action":"Self-test: all unit tests pass, types clean","files_touched":[],"outcome":"pass","notes":"3/3 tests green","duration_seconds":0}
```

### Step 5: TEST-2 (Integration Test)

**Who:** QA Engineer

**Process:**
1. Pull the changes
2. Run the full test suite (not just touched modules)
3. Validate API contracts (request/response schemas match)
4. Check cross-module impacts (does this change break other modules?)
5. Database migration test (if schema changed)
6. If failure: log detailed failure, return to BUILD with notes

**Pass criteria:**
- Full test suite passes
- No contract violations
- No cross-module regressions

**Log:**
```json
{"task_id":"POLY-XXX","timestamp":"...","phase":"test-2","action":"Integration tests pass","files_touched":[],"outcome":"pass","notes":"Full suite: 47/47","duration_seconds":0}
```

### Step 6: TEST-3 (Staging Test)

**Who:** QA Engineer + DevOps Engineer

**Process:**
1. Deploy to staging environment
2. Run E2E flow (user journey through the feature)
3. Performance baseline (response times within acceptable range)
4. Error handling test (what happens on bad input, timeouts, etc.)
5. If failure: document in incident log, return to BUILD

**Pass criteria:**
- E2E flow completes successfully
- Response times within baseline
- Error responses are proper (not 500s)

**Log:**
```json
{"task_id":"POLY-XXX","timestamp":"...","phase":"test-3","action":"Staging E2E verified","files_touched":[],"outcome":"pass","notes":"p95 latency: 120ms","duration_seconds":0}
```

### Step 7: VER-1 (Peer Review)

**Who:** Peer Engineer (rotating, never the same person who built)

**Process:**
1. Read the diff
2. Check: correctness, edge cases, error handling
3. Check: security (no secrets, no SQL injection, proper auth checks)
4. Check: code quality (naming, structure, comments where needed)
5. Approve or request changes with specific line references

**Pass criteria:**
- No blocking issues
- Security concerns addressed
- Code is readable and maintainable

**Log:**
```json
{"task_id":"POLY-XXX","timestamp":"...","phase":"verify-1","action":"Peer review approved","files_touched":[],"outcome":"pass","notes":"Clean, one minor suggestion taken","duration_seconds":0}
```

### Step 8: VER-2 (Tech Lead Review)

**Who:** Relevant Tech Lead (backend-lead, frontend-lead, or devops-lead)

**Process:**
1. Review architectural impact
2. Check patterns align with codebase conventions
3. Assess scalability implications
4. Verify test coverage is adequate
5. Approve or request changes

**Pass criteria:**
- Patterns are consistent
- No architectural debt introduced
- Test coverage adequate

**Log:**
```json
{"task_id":"POLY-XXX","timestamp":"...","phase":"verify-2","action":"Tech lead approved","files_touched":[],"outcome":"pass","notes":"Good pattern adherence","duration_seconds":0}
```

### Step 9: VER-3 (CTO Sign-off)

**Who:** CTO

**Required for:** Auth changes, DB schema changes, billing changes, security-sensitive code
**Optional for:** Feature additions, UI changes, documentation

**Process:**
1. Quick security audit
2. Business impact assessment
3. Final approval or escalation to CEO

**Log:**
```json
{"task_id":"POLY-XXX","timestamp":"...","phase":"verify-3","action":"CTO signed off","files_touched":[],"outcome":"pass","notes":"Approved for production","duration_seconds":0}
```

## Failure Handling

If any TEST or VERIFY phase fails:

1. Log the failure with details
2. Route back to BUILD with failure notes
3. Engineer fixes the issue
4. Restart from TEST-1
5. After 3 failures: escalate to Engineering Manager
6. After 5 failures: escalate to CTO

## Emergency Bypass

For P0 production incidents only:
- CEO or CTO can authorize a hotfix bypass
- Still requires TEST-1 and VER-1 minimum
- Full pipeline must be completed within 24 hours after hotfix
