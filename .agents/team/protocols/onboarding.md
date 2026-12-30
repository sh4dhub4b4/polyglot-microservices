# Onboarding Protocol

## For New Team Members

### Day 1: Setup & Access

1. **Environment Setup**
   - Clone the repo
   - Run `docker compose` setup
   - Verify local dev environment works
   - Get database access (read-only initially)

2. **Access Provisioning**
   - GitHub repo access
   - Staging environment access
   - Monitoring dashboards (read-only)
   - Team communication channels

3. **Read These First**
   - `.agents/team/README.md` — team structure and workflow
   - `.agents/team/roles/{your-role}.md` — your role definition
   - `docs/prd.md` — product requirements
   - `SRS.md` — technical specifications
   - `BRS.md` — business requirements

### Day 2-3: Codebase Orientation

1. **Architecture Walkthrough** (with Tech Lead)
   - System diagram and data flow
   - Key services and their responsibilities
   - Database schema overview
   - Deployment pipeline

2. **Codebase Tour**
   - Read through your domain's files (see Domain Ownership in your role file)
   - Understand the ORM models
   - Trace a request from API endpoint to database
   - Review recent PRs in your domain

3. **Build & Run**
   - Build the project locally
   - Run the test suite
   - Make a trivial change and deploy to staging

### Day 4-5: First Task

1. **Shadow an Engineer** — observe their workflow for a day
2. **Pick a trivial task** — small bug fix or documentation update
3. **Full pipeline** — go through ANALYZE → ASSIGN → BUILD → TEST → VERIFY
4. **Get your first PR reviewed** — learn the review culture

### Week 2: Integration

1. **Attend all ceremonies** — standup, planning, review
2. **Pick a medium task** — your first real feature or fix
3. **Meet cross-functional partners** — PM, QA, other leads
4. **Update your work log** — start logging under your category

## For Engineering Manager

### Before Day 1
- [ ] Role file customized with team-specific details
- [ ] Work log initialized (check `logs/{role}-log.json`)
- [ ] Staging access provisioned
- [ ] Buddy assigned (peer engineer)

### Week 1 Checklist
- [ ] Environment setup complete
- [ ] Codebase orientation done
- [ ] First trivial task completed
- [ ] First PR reviewed
- [ ] All team members introduced

### Month 1 Checklist
- [ ] Completed 3-5 tasks through full pipeline
- [ ] Comfortable with the task pipeline (ANALYZE → VERIFY)
- [ ] Knows when to escalate and to whom
- [ ] Contributing to code reviews
- [ ] Familiar with monitoring and incident response

## Buddy System

Each new hire is paired with a buddy:
- **Role:** Same or similar role
- **Responsibility:** Available for questions, reviews first PR, introduces to team
- **Duration:** 2 weeks minimum
- **Time commitment:** ~30 min/day for the first week
