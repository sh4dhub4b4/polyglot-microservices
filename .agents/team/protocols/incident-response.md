# Incident Response Protocol

## Severity Levels

| Level | Description | Response Time | Example |
|-------|-------------|--------------|---------|
| **P0** | Production down, data loss risk | 15 minutes | DB connection pool exhausted, auth service down |
| **P1** | Major feature broken, no workaround | 1 hour | Code execution engine failing for all languages |
| **P2** | Feature degraded, workaround exists | 4 hours | Gradebook showing stale data, slow API responses |
| **P3** | Minor issue, cosmetic | Next sprint | Typo in UI, chart alignment off |

## Incident Response Flow

```
Detect -> Triage -> Mitigate -> Resolve -> Post-mortem
```

### Step 1: Detect
- Monitoring alert fires (Prometheus/Grafana)
- User report (support ticket or direct)
- Automated test failure in staging/production

### Step 2: Triage
- **Who:** On-call engineer (rotating weekly)
- **What:** Determine P0-P3 severity
- **Action:** Create incident channel/thread, notify affected parties

Severity notification:
- P0: CTO + Engineering Manager + affected team
- P1: CTO + affected team
- P2: Engineering Manager + affected team
- P3: Team lead

### Step 3: Mitigate
- **P0:** Rollback first, investigate second. Get service stable.
- **P1:** Apply hotfix or rollback. Service partially restored.
- **P2:** Apply fix in next deployment cycle.
- **P3:** Log and schedule.

### Step 4: Resolve
- Fix deployed and verified
- Monitoring confirms stability (30 min observation for P0/P1)
- Incident ticket updated with resolution

### Step 5: Post-mortem (P0 and P1 only)
- Blameless post-mortem within 48 hours
- Root cause analysis
- Action items assigned with deadlines
- Process improvements documented

## Roles During Incidents

| Role | P0 | P1 | P2 | P3 |
|------|----|----|----|----|
| CEO | Notified | — | — | — |
| CTO | Leads response | Oversees | — | — |
| Eng Manager | Coordinates team | Coordinates | Notified | — |
| DevOps Lead | Infrastructure | Infrastructure | — | — |
| Relevant Engineer | Hotfix | Hotfix | Fix | Fix |
| QA Engineer | Verify fix | Verify fix | — | — |

## Hotfix Protocol

1. Create branch: `hotfix/POLY-{id}-{brief-desc}`
2. Minimal change — fix the bug, nothing else
3. Fast-track: TEST-1 (self) + VER-1 (peer) minimum
4. Deploy to production
5. Full pipeline (TEST-2, TEST-3, VER-2, VER-3) within 24 hours
6. Log all actions in work logs under the relevant category

## Rollback Checklist

Before rolling back:
1. Confirm the previous version was stable
2. Check if any DB migrations need reverting
3. Notify team of rollback
4. Execute rollback
5. Verify service restoration
6. Monitor for 30 minutes
