# Code Review Protocol

## When This Applies

Every VER-1 and VER-2 phase of the task pipeline.

## Review Checklist

### Correctness
- [ ] Code does what the acceptance criteria says
- [ ] Edge cases handled (empty input, null, boundary values)
- [ ] Error paths return proper status codes and messages
- [ ] No logic bugs in conditional flows

### Security (auth-engineer reviews all auth changes)
- [ ] No secrets or keys in code
- [ ] SQL injection prevention (parameterized queries only)
- [ ] Input validation at trust boundaries
- [ ] RBAC checks present where needed
- [ ] CORS not widened unnecessarily

### Code Quality
- [ ] Follows existing codebase conventions (read neighboring files first)
- [ ] No dead code or commented-out blocks
- [ ] Function/method length reasonable (< 50 lines preferred)
- [ ] Variable/function names are descriptive
- [ ] No magic numbers — use constants

### Testing
- [ ] Unit tests present for new logic
- [ ] Tests cover happy path + at least 2 edge cases
- [ ] Tests are readable and self-documenting

### Database (database-engineer reviews all schema changes)
- [ ] Migration has rollback plan
- [ ] Indexes added for query patterns
- [ ] No N+1 query patterns
- [ ] Foreign key relationships correct

## Review Process

1. **Reviewer reads the diff** — not just the file, the diff
2. **Reviewer checks the task ID** — commits match the task
3. **Reviewer tests locally** — if uncertain, run the code
4. **Comments are specific** — line numbers, exact suggestions
5. **Approval is explicit** — "LGTM" or approve button, not implicit

## Escalation Rules

| Issue Type | Action |
|-----------|--------|
| Minor style issue | Comment, don't block |
| Logic bug | Block, request fix |
| Security concern | Block, notify CTO |
| Architecture deviation | Block, discuss with lead |
| Performance regression | Block, request optimization |

## Review Turnaround

- VER-1 (peer): within 4 hours
- VER-2 (lead): within 8 hours
- VER-3 (CTO): within 24 hours
- P0 hotfix: within 1 hour for all reviews
