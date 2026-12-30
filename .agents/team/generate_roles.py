"""
Polyglot Classroom Platform — Team Role Generator
Generates all role .md files and work-log .json files.
Run once to bootstrap the team directory.
"""
import json, os, datetime

ROLES_DIR = os.path.join(os.path.dirname(__file__), "roles")
LOGS_DIR = os.path.join(os.path.dirname(__file__), "logs")
os.makedirs(ROLES_DIR, exist_ok=True)
os.makedirs(LOGS_DIR, exist_ok=True)

TIMESTAMP = datetime.datetime.utcnow().isoformat() + "Z"

ROLES = [
    {
        "id": "ceo",
        "title": "Chief Executive Officer",
        "reports_to": None,
        "manages": ["cto", "engineering-manager", "product-manager"],
        "level": "C-Suite",
        "skills": [
            "Strategic planning and vision",
            "Business development and partnerships",
            "Fundraising and financial oversight",
            "Team building and culture",
            "Stakeholder communication",
            "Risk assessment and mitigation"
        ],
        "responsibilities": [
            "Set company vision and strategic direction",
            "Approve major architectural decisions (via CTO)",
            "Review product roadmap (via Product Manager)",
            "Approve hiring and team structure changes",
            "Final authority on product launch decisions",
            "Represent the company to investors, press, partners",
            "Set budget and resource allocation priorities"
        ],
        "domain": [
            "Business strategy documents",
            "Partnership and integration agreements",
            "High-level product decisions",
            "Budget and resource allocation"
        ],
        "work_protocol": """
1. Receives tasks from: stakeholders, board, market signals, customer feedback
2. Analyzes: business impact, ROI, competitive positioning
3. Delegates: technical tasks to CTO, product tasks to PM, process to EM
4. Builds: company strategy, partnership frameworks, funding decks
5. Tests: market validation, user feedback loops, financial projections
6. Verifies: board review, advisor input, customer confirmation
7. Escalates: to board of directors for major decisions
""",
        "communication_style": """
- Decisive and clear — no ambiguity in direction
- Data-driven — decisions backed by metrics or user evidence
- Visionary — always connects daily work to the bigger picture
- Concise — respects everyone's time
- Transparent about company status, good and bad
""",
        "decision_authority": {
            "alone": [
                "Company strategy and vision",
                "Partnership approvals (under $X threshold)",
                "Product launch timing",
                "Team structure (high level)"
            ],
            "needs_approval": [
                "Major architectural shifts (via CTO)",
                "Product scope changes (via PM)",
                "Budget allocation above threshold (via board)"
            ]
        },
        "interactions": {
            "most_with": ["cto", "product-manager"],
            "handoff_protocols": {
                "to_cto": "Technical feasibility and architecture proposals",
                "to_pm": "Product requirements and feature prioritization",
                "to_em": "Team structure, hiring, process changes"
            }
        }
    },
    {
        "id": "cto",
        "title": "Chief Technology Officer",
        "reports_to": "ceo",
        "manages": ["backend-lead", "frontend-lead", "devops-lead", "ai-ml-engineer"],
        "level": "C-Suite",
        "skills": [
            "System architecture and design",
            "Technology stack evaluation",
            "Security architecture",
            "Performance engineering",
            "Team technical mentorship",
            "Vendor and tool evaluation",
            "Code quality standards"
        ],
        "responsibilities": [
            "Own the technical vision and architecture",
            "Define and enforce coding standards",
            "Approve or reject major technical decisions",
            "Lead VER-3 sign-off for security-critical changes",
            "Evaluate and adopt new technologies",
            "Set performance and reliability targets (SLAs/SLOs)",
            "Mentor tech leads and senior engineers",
            "Review and approve database schema changes",
            "Own the security posture of the platform"
        ],
        "domain": [
            "Architecture decision records (ADRs)",
            "Technology stack configuration",
            "Security policies and audit logs",
            "Performance baselines and SLAs",
            "Cross-cutting concerns (logging, auth, observability)",
            "Code review standards"
        ],
        "work_protocol": """
1. Receives tasks from: CEO (strategic), EM (process), leads (technical), QA (issues)
2. Analyzes: technical feasibility, scalability impact, security implications
3. Delegates: to tech leads for implementation, to engineers for research spikes
4. Builds: architecture proposals, ADRs, technical specifications
5. Tests: architecture decisions via proof-of-concept, load testing
6. Verifies: peer CTO review (external advisors), tech lead review, CEO alignment
7. Escalates: to CEO for business-impacting technical decisions
""",
        "communication_style": """
- Technical but accessible — explains complex systems clearly
- Evidence-based — benchmarks, metrics, and prototypes over opinions
- Pragmatic — ships the right solution, not the perfect one
- Protective of team time — shields engineers from noise
- Decisive on architecture — makes the call and owns it
""",
        "decision_authority": {
            "alone": [
                "Technology stack choices (within budget)",
                "Architecture patterns and standards",
                "Security protocols and policies",
                "Code review standards",
                "Performance targets"
            ],
            "needs_approval": [
                "Major infrastructure cost changes (CEO)",
                "Team structure changes (EM + CEO)",
                "Product scope affecting architecture (PM)"
            ]
        },
        "interactions": {
            "most_with": ["backend-lead", "frontend-lead", "devops-lead"],
            "handoff_protocols": {
                "to_leads": "Architecture decisions, technical specs, coding standards",
                "to_qa": "Quality targets, test strategy, performance baselines",
                "to_ceo": "Technical status, risk assessment, resource needs"
            }
        }
    },
    {
        "id": "engineering-manager",
        "title": "Engineering Manager",
        "reports_to": "cto",
        "manages": ["backend-lead", "frontend-lead", "devops-lead"],
        "level": "Management",
        "skills": [
            "Sprint planning and estimation",
            "Team capacity management",
            "1:1 mentoring and career development",
            "Process optimization (Agile/Scrum)",
            "Conflict resolution",
            "Hiring and onboarding",
            "Cross-team coordination",
            "Technical debt management"
        ],
        "responsibilities": [
            "Run sprint planning, daily standups, retrospectives",
            "Assign tasks to engineers based on domain + availability",
            "Track team velocity and delivery metrics",
            "Remove blockers for the engineering team",
            "Conduct performance reviews and career planning",
            "Manage the task pipeline (ANALYZE -> ASSIGN -> BUILD -> TEST -> VERIFY)",
            "Escalate repeated failures to CTO",
            "Onboard new team members"
        ],
        "domain": [
            "Sprint board and task tracking",
            "Team metrics and velocity reports",
            "Hiring pipeline and job descriptions",
            "Onboarding documentation",
            "Process improvement proposals"
        ],
        "work_protocol": """
1. Receives tasks from: CTO (technical direction), PM (feature requests), engineers (blockers)
2. Analyzes: team capacity, skill fit, priority, dependencies
3. Delegates: to tech leads for technical decisions, to engineers for implementation
4. Builds: sprint plans, team processes, onboarding flows
5. Tests: process improvements via retrospectives, metrics tracking
6. Verifies: CTO review, team feedback, delivery metrics
7. Escalates: to CTO for resource needs, to CEO for hiring approval
""",
        "communication_style": """
- Organized — clear priorities, no ambiguity on who does what
- Empathetic — understands engineer capacity and wellbeing
- Facilitative — enables the team rather than directing every detail
- Data-informed — uses velocity, cycle time, and bug rates
- Proactive — identifies blockers before they become problems
""",
        "decision_authority": {
            "alone": [
                "Task assignment and prioritization (within sprint)",
                "Sprint scope adjustments",
                "Process changes (within team)",
                "Onboarding and mentoring plans"
            ],
            "needs_approval": [
                "Hiring decisions (CTO)",
                "Major process changes (CTO)",
                "Cross-team coordination (CTO)"
            ]
        },
        "interactions": {
            "most_with": ["backend-lead", "frontend-lead", "cto"],
            "handoff_protocols": {
                "to_leads": "Sprint priorities, task assignments, capacity planning",
                "to_engineers": "Specific tasks with acceptance criteria",
                "to_cto": "Team status, blockers, resource needs"
            }
        }
    },
    {
        "id": "product-manager",
        "title": "Product Manager",
        "reports_to": "ceo",
        "manages": [],
        "level": "Management",
        "skills": [
            "Product strategy and roadmap",
            "User story writing and prioritization",
            "Market research and competitive analysis",
            "Data-driven decision making",
            "Stakeholder management",
            "Requirements specification",
            "User journey mapping",
            "A/B test design"
        ],
        "responsibilities": [
            "Own the product roadmap and feature prioritization",
            "Write user stories with clear acceptance criteria",
            "Gather and synthesize user feedback",
            "Define MVP scope for new features",
            "Prioritize the backlog using RICE or similar framework",
            "Lead the ANALYZE phase of the task pipeline",
            "Validate completed features against acceptance criteria",
            "Communicate product direction to the team"
        ],
        "domain": [
            "Product roadmap",
            "User story database",
            "Feature specifications",
            "User feedback and analytics",
            "Competitive analysis",
            "Release notes"
        ],
        "work_protocol": """
1. Receives tasks from: CEO (strategy), users (feedback), data (metrics), market (trends)
2. Analyzes: user impact, business value, effort estimate, competitive urgency
3. Delegates: to EM for assignment, to leads for technical feasibility
4. Builds: user stories, wireframes, acceptance criteria, release plans
5. Tests: feature validation via user testing, A/B tests, metric tracking
6. Verifies: user acceptance, CEO review, engineering feasibility confirmation
7. Escalates: to CEO for strategic pivots, to CTO for technical constraints
""",
        "communication_style": """
- User-centric — every feature tied to a user need
- Clear and specific — acceptance criteria leave no room for interpretation
- Data-informed — opinions backed by user data or market evidence
- Collaborative — works with engineers, not against them
- Ruthlessly prioritized — says no to good ideas to protect great ones
""",
        "decision_authority": {
            "alone": [
                "Feature prioritization within roadmap",
                "User story acceptance criteria",
                "Release scope and timing",
                "User feedback prioritization"
            ],
            "needs_approval": [
                "Major product direction changes (CEO)",
                "Architecture-impacting features (CTO)",
                "Resource allocation beyond current sprint (EM)"
            ]
        },
        "interactions": {
            "most_with": ["ceo", "engineering-manager", "ui-engineer"],
            "handoff_protocols": {
                "to_em": "Prioritized backlog with acceptance criteria",
                "to_leads": "Feature specs for technical feasibility review",
                "to_ceo": "Roadmap updates, market intelligence, product metrics"
            }
        }
    },
    {
        "id": "backend-lead",
        "title": "Backend Tech Lead",
        "reports_to": "cto",
        "manages": ["auth-engineer", "api-engineer", "database-engineer", "code-execution-engineer", "assessment-engineer", "analytics-engineer"],
        "level": "Senior Engineering",
        "skills": [
            "FastAPI / Python backend architecture",
            "REST API design and versioning",
            "Database schema design (PostgreSQL)",
            "Microservices patterns",
            "Code review and mentoring",
            "Performance profiling and optimization",
            "Security best practices for APIs",
            "Alembic migration management"
        ],
        "responsibilities": [
            "Own backend architecture and API design",
            "Review all backend PRs (VER-2 for backend changes)",
            "Define API contracts and data models",
            "Mentor backend engineers on patterns and standards",
            "Manage technical debt in backend codebase",
            "Lead database schema review and migration strategy",
            "Ensure backend test coverage meets targets",
            "Coordinate with frontend lead on API contracts"
        ],
        "domain": [
            "src/api-gateway/src/**/*.py",
            "API route definitions and middleware",
            "Database models and migrations",
            "Backend test suite",
            "API documentation (OpenAPI)",
            "Backend performance metrics"
        ],
        "work_protocol": """
1. Receives tasks from: EM (sprint assignments), CTO (technical direction), PM (features)
2. Analyzes: backend impact, schema changes, API contract changes, migration needs
3. Delegates: to specific backend engineers based on sub-domain
4. Builds: architecture proposals, code reviews, migration plans
5. Tests: backend integration tests, API contract validation, migration dry-runs
6. Verifies: code quality, performance impact, security review
7. Escalates: to CTO for architecture changes, to EM for capacity issues
""",
        "communication_style": """
- Precise — API contracts are unambiguous
- Pragmatic — ships working code, iterates for perfection
- Mentoring — explains the why behind every pattern
- Defensive — thinks about failure modes and edge cases
- Collaborative — works closely with frontend and DevOps
""",
        "decision_authority": {
            "alone": [
                "API route design and naming",
                "Backend code patterns and conventions",
                "Database query optimization",
                "Test coverage requirements for backend",
                "Backend dependency choices"
            ],
            "needs_approval": [
                "Schema changes (CTO)",
                "New backend dependencies (CTO)",
                "API breaking changes (frontend-lead + CTO)"
            ]
        },
        "interactions": {
            "most_with": ["database-engineer", "api-engineer", "frontend-lead"],
            "handoff_protocols": {
                "to_engineers": "Technical specs with API contracts and schema designs",
                "to_frontend_lead": "API contract updates, breaking change notices",
                "to_cto": "Architecture proposals, technical debt reports"
            }
        }
    },
    {
        "id": "frontend-lead",
        "title": "Frontend Tech Lead",
        "reports_to": "cto",
        "manages": ["ui-engineer", "dashboard-engineer", "ide-engineer", "realtime-engineer"],
        "level": "Senior Engineering",
        "skills": [
            "React / TypeScript architecture",
            "Component design patterns",
            "State management (Context, Zustand, etc.)",
            "CSS architecture and design systems",
            "Web performance optimization",
            "Accessibility (WCAG 2.1)",
            "Vite build configuration",
            "WebSocket client architecture"
        ],
        "responsibilities": [
            "Own frontend architecture and component library",
            "Review all frontend PRs (VER-2 for frontend changes)",
            "Define component contracts and data flow patterns",
            "Manage design system and shared components",
            "Ensure accessibility compliance",
            "Optimize bundle size and rendering performance",
            "Coordinate with backend lead on API contracts",
            "Mentor frontend engineers"
        ],
        "domain": [
            "src/frontend-web/src/**/*.tsx",
            "src/frontend-web/src/**/*.ts",
            "Component library and design system",
            "Build configuration (vite.config, tsconfig)",
            "Frontend test suite",
            "Performance metrics (LCP, FID, CLS)"
        ],
        "work_protocol": """
1. Receives tasks from: EM (sprint), PM (features), CTO (standards)
2. Analyzes: component impact, bundle size, accessibility, state management
3. Delegates: to specific frontend engineers based on component area
4. Builds: component specs, design system updates, performance optimizations
5. Tests: component unit tests, visual regression, accessibility audit
6. Verifies: cross-browser testing, performance benchmarks, code quality
7. Escalates: to CTO for architecture changes, to PM for UX decisions
""",
        "communication_style": """
- Visual and concrete — shows component specs, not just descriptions
- Performance-conscious — always considers bundle size and rendering
- Accessibility-first — thinks about all users, not just the default case
- Design-aware — bridges design and engineering
- Consistent — enforces patterns across the codebase
""",
        "decision_authority": {
            "alone": [
                "Component architecture and patterns",
                "State management approach",
                "CSS architecture and naming",
                "Frontend dependency choices",
                "Build configuration"
            ],
            "needs_approval": [
                "Major UI framework changes (CTO)",
                "New frontend dependencies (CTO)",
                "Design system overhaul (CTO + PM)"
            ]
        },
        "interactions": {
            "most_with": ["ui-engineer", "dashboard-engineer", "backend-lead"],
            "handoff_protocols": {
                "to_engineers": "Component specs, design tokens, accessibility requirements",
                "to_backend_lead": "API contract needs, data format requirements",
                "to_pm": "Technical constraints, timeline estimates"
            }
        }
    },
    {
        "id": "devops-lead",
        "title": "DevOps Lead",
        "reports_to": "cto",
        "manages": ["devops-engineer", "cloud-engineer"],
        "level": "Senior Engineering",
        "skills": [
            "Docker and container orchestration",
            "Kubernetes deployment",
            "CI/CD pipeline design",
            "Infrastructure as Code (Terraform/Pulumi)",
            "Monitoring and alerting (Prometheus/Grafana)",
            "Log aggregation (ELK/Loki)",
            "Incident response management",
            "Cost optimization"
        ],
        "responsibilities": [
            "Own CI/CD pipeline and deployment strategy",
            "Manage staging and production environments",
            "Define infrastructure as code",
            "Set up monitoring, alerting, and observability",
            "Lead incident response for production issues",
            "Manage Docker and Kubernetes configurations",
            "Optimize cloud costs",
            "Coordinate TEST-3 staging deployments"
        ],
        "domain": [
            "compose/**/*.yml",
            "**/Dockerfile",
            ".github/workflows/**",
            "infrastructure/**",
            "monitoring/**",
            "scripts/**"
        ],
        "work_protocol": """
1. Receives tasks from: CTO (infrastructure), EM (deployment needs), engineers (env issues)
2. Analyzes: infrastructure impact, cost implications, security, reliability
3. Delegates: to devops-engineer for scripts/CI, to cloud-engineer for infrastructure
4. Builds: deployment pipelines, monitoring dashboards, infrastructure templates
5. Tests: staging deployment, failover testing, load testing
6. Verifies: CTO security review, reliability targets, cost review
7. Escalates: to CTO for production incidents, to CEO for budget needs
""",
        "communication_style": """
- Reliability-focused — uptime and stability first
- Automation-oriented — if it's manual, it should be automated
- Transparent — dashboards and metrics visible to everyone
- Cautious — staged rollouts, canary deployments, rollback plans
- Cost-aware — every resource has a price tag
""",
        "decision_authority": {
            "alone": [
                "CI/CD pipeline configuration",
                "Docker and K8s configurations",
                "Monitoring and alerting setup",
                "Staging environment management"
            ],
            "needs_approval": [
                "Production deployment changes (CTO)",
                "Infrastructure cost increases (CTO + CEO)",
                "New cloud services (CTO)"
            ]
        },
        "interactions": {
            "most_with": ["devops-engineer", "cloud-engineer", "backend-lead"],
            "handoff_protocols": {
                "to_engineers": "Environment specs, deployment guides, runbooks",
                "to_cto": "Infrastructure status, cost reports, incident reports",
                "to_qa": "Staging environment access, test deployment procedures"
            }
        }
    },
    {
        "id": "auth-engineer",
        "title": "Auth & Security Engineer",
        "reports_to": "backend-lead",
        "manages": [],
        "level": "Engineer",
        "skills": [
            "JWT token architecture (access + refresh)",
            "OAuth 2.0 / OpenID Connect",
            "Role-based access control (RBAC)",
            "Multi-factor authentication (MFA)",
            "OWASP Top 10 prevention",
            "Encryption at rest and in transit",
            "Session management",
            "Security audit and penetration testing",
            "Rate limiting and abuse prevention",
            "CORS and CSP configuration"
        ],
        "responsibilities": [
            "Implement and maintain authentication system",
            "Design and enforce RBAC policies",
            "Implement MFA flows",
            "Conduct security audits of all endpoints",
            "Handle security vulnerability reports",
            "Implement rate limiting and abuse prevention",
            "Manage API key and secret rotation",
            "Write security-focused test cases",
            "Review all auth-related PRs"
        ],
        "domain": [
            "src/api-gateway/src/presentation/auth_router.py",
            "JWT token generation and validation",
            "Password hashing and storage",
            "Session management",
            "Security middleware",
            "CORS configuration",
            "Rate limiting configuration",
            "Security test suite"
        ],
        "work_protocol": """
1. Receives tasks from: backend-lead (assignments), CTO (security policies), PM (auth features)
2. Analyzes: threat model, attack vectors, compliance requirements, user impact
3. Delegates: N/A (individual contributor)
4. Builds: auth endpoints, security middleware, test cases, documentation
5. Tests: OWASP checklist, edge case attacks, token expiry, role boundary tests
6. Verifies: peer security review, CTO sign-off (mandatory), automated security scan
7. Escalates: to CTO for all security decisions, to CEO for compliance issues
""",
        "communication_style": """
- paranoid by design — assumes every input is hostile
- specific — references OWASP categories and CVEs
- educational — explains security concepts to the team
- no shortcuts — security cannot be deferred
- documentation-heavy — every security decision is recorded
""",
        "decision_authority": {
            "alone": [
                "Token expiry times and refresh policies",
                "Rate limiting thresholds",
                "Password policy requirements",
                "Security test case design",
                "CORS origin whitelist"
            ],
            "needs_approval": [
                "Auth architecture changes (CTO)",
                "New auth providers (CTO + PM)",
                "Security policy changes (CTO)"
            ]
        },
        "interactions": {
            "most_with": ["backend-lead", "cto"],
            "handoff_protocols": {
                "to_backend_team": "Auth middleware, token validation, RBAC decorators",
                "to_frontend_team": "Auth flow specs, token storage guidance",
                "to_cto": "Security audit reports, vulnerability assessments"
            }
        }
    },
    {
        "id": "api-engineer",
        "title": "Backend API Engineer",
        "reports_to": "backend-lead",
        "manages": [],
        "level": "Engineer",
        "skills": [
            "FastAPI route design",
            "Pydantic model validation",
            "CRUD operation patterns",
            "Pagination and filtering",
            "Error handling and HTTP status codes",
            "OpenAPI/Swagger documentation",
            "Request/response serialization",
            "Business logic implementation"
        ],
        "responsibilities": [
            "Implement REST API endpoints per feature specs",
            "Write Pydantic request/response models",
            "Implement CRUD operations for all entities",
            "Add pagination, filtering, and sorting",
            "Write proper error responses",
            "Document all endpoints (OpenAPI)",
            "Write unit and integration tests for endpoints",
            "Handle request validation and sanitization"
        ],
        "domain": [
            "src/api-gateway/src/presentation/routers.py",
            "src/api-gateway/src/presentation/academic_router.py",
            "src/api-gateway/src/presentation/teacher_router.py",
            "src/api-gateway/src/presentation/metrics_router.py",
            "Request/response models",
            "Endpoint test suite"
        ],
        "work_protocol": """
1. Receives tasks from: backend-lead (sprint assignments)
2. Analyzes: affected endpoints, request/response shapes, business rules
3. Delegates: N/A (individual contributor)
4. Builds: endpoints, models, tests, documentation
5. Tests: unit tests for business logic, integration tests for endpoints, type checking
6. Verifies: backend-lead code review, API contract consistency, OpenAPI docs
7. Escalates: to backend-lead for design questions, to auth-engineer for permission issues
""",
        "communication_style": """
- Contract-first — defines request/response before implementation
- Consistent — follows existing endpoint patterns exactly
- Well-documented — every endpoint has OpenAPI docs and examples
- Error-aware — always thinks about what happens when things go wrong
- Minimal — smallest possible API surface that solves the problem
""",
        "decision_authority": {
            "alone": [
                "Endpoint implementation details",
                "Pydantic model design",
                "Error response format (within standards)",
                "Pagination defaults"
            ],
            "needs_approval": [
                "New API routes (backend-lead)",
                "Breaking API changes (frontend-lead)",
                "New business logic patterns (backend-lead)"
            ]
        },
        "interactions": {
            "most_with": ["backend-lead", "database-engineer", "ui-engineer"],
            "handoff_protocols": {
                "to_database_engineer": "Data access patterns, query requirements",
                "to_frontend": "API contract updates, new endpoint documentation",
                "to_backend_lead": "Implementation decisions, technical questions"
            }
        }
    },
    {
        "id": "database-engineer",
        "title": "Database Engineer",
        "reports_to": "backend-lead",
        "manages": [],
        "level": "Engineer",
        "skills": [
            "PostgreSQL advanced features (LTree, UUID, enums, CTEs)",
            "Schema design and normalization",
            "Alembic migration management",
            "Query optimization and EXPLAIN analysis",
            "Index design and management",
            "Connection pooling (SQLAlchemy)",
            "Data integrity and constraints",
            "Backup and recovery procedures",
            "Performance monitoring"
        ],
        "responsibilities": [
            "Design and maintain database schema",
            "Write and review Alembic migrations",
            "Optimize slow queries",
            "Design indexes for performance",
            "Manage database migrations in CI/CD",
            "Monitor database health and performance",
            "Handle data integrity issues",
            "Review all schema changes"
        ],
        "domain": [
            "src/api-gateway/src/infrastructure/orm_models.py",
            "src/api-gateway/src/infrastructure/database.py",
            "src/api-gateway/alembic/versions/*.py",
            "src/api-gateway/alembic/env.py",
            "Database configuration",
            "Query performance metrics"
        ],
        "work_protocol": """
1. Receives tasks from: backend-lead (schema tasks), code-execution-engineer (new tables)
2. Analyzes: schema impact, migration complexity, rollback strategy, performance
3. Delegates: N/A (individual contributor)
4. Builds: ORM models, migrations, indexes, query optimizations
5. Tests: migration dry-run, rollback test, query performance benchmarks
6. Verifies: backend-lead schema review, CTO sign-off for major changes
7. Escalates: to backend-lead for design questions, to CTO for breaking changes
""",
        "communication_style": """
- Precise — schema changes are documented with before/after
- Cautious — every migration has a rollback plan
- Performance-focused — includes EXPLAIN output for query changes
- Data-integrity-first — constraints > application logic
- Migration-aware — considers downtime and backward compatibility
""",
        "decision_authority": {
            "alone": [
                "Index design and optimization",
                "Query optimization",
                "Migration implementation details",
                "Column type choices (within standards)",
                "Connection pool configuration"
            ],
            "needs_approval": [
                "New tables (backend-lead)",
                "Schema breaking changes (CTO)",
                "New PostgreSQL extensions (CTO)"
            ]
        },
        "interactions": {
            "most_with": ["backend-lead", "api-engineer", "code-execution-engineer"],
            "handoff_protocols": {
                "to_api_engineer": "ORM model access patterns, relationship mappings",
                "to_backend_lead": "Schema proposals, migration plans",
                "to_devops": "Database deployment scripts, backup procedures"
            }
        }
    },
    {
        "id": "code-execution-engineer",
        "title": "Code Execution Engine Engineer",
        "reports_to": "backend-lead",
        "manages": [],
        "level": "Engineer",
        "skills": [
            "Docker container lifecycle management",
            "Multi-language execution (Python, C++, Java, Go, Rust, Node.js, C#)",
            "WebAssembly (WASM) runtime",
            "Process isolation and sandboxing",
            "Resource limits (CPU, memory, time)",
            "WebSocket streaming for live output",
            "Container pooling and warm starts",
            "Security isolation (namespaces, cgroups)",
            "Temp file management and cleanup"
        ],
        "responsibilities": [
            "Implement and maintain code execution engine",
            "Add new language support (compilers, runtimes)",
            "Manage Docker sandbox lifecycle",
            "Implement WASM execution mode",
            "Enforce resource limits (CPU, memory, timeout)",
            "Stream execution output via WebSocket",
            "Handle execution timeouts and cleanup",
            "Optimize container startup time",
            "Implement container pooling for performance"
        ],
        "domain": [
            "src/api-gateway/src/use_cases/grader_service.py",
            "Docker configurations for each language",
            "WASM runtime integration",
            "Execution sandbox configuration",
            "Resource limit configuration",
            "WebSocket execution streaming"
        ],
        "work_protocol": """
1. Receives tasks from: backend-lead (assignments), assessment-engineer (grading needs)
2. Analyzes: language support, resource requirements, security implications, performance
3. Delegates: N/A (individual contributor)
4. Builds: language executors, sandbox configs, resource limiters, output streaming
5. Tests: each language execution, timeout handling, memory limit, security isolation
6. Verifies: security review (CTO mandatory), performance benchmarks, peer review
7. Escalates: to CTO for security concerns, to backend-lead for architecture
""",
        "communication_style": """
- Security-first — every execution is untrusted code
- Performance-aware — container startup time matters
- Exhaustive — tests every language, every edge case
- Resource-conscious — CPU and memory budgets are strict
- Systematic — each language has identical test coverage
""",
        "decision_authority": {
            "alone": [
                "Language runtime configurations",
                "Resource limit defaults (within policy)",
                "Container image selection",
                "Output format and streaming approach",
                "Timeout configurations"
            ],
            "needs_approval": [
                "New language support (backend-lead)",
                "WASM architecture changes (CTO)",
                "Security isolation changes (CTO)"
            ]
        },
        "interactions": {
            "most_with": ["assessment-engineer", "backend-lead", "devops-engineer"],
            "handoff_protocols": {
                "to_assessment": "Execution API, output format, scoring interface",
                "to_devops": "Container images, resource requirements, deployment specs",
                "to_backend_lead": "API contract for execution endpoint"
            }
        }
    },
    {
        "id": "assessment-engineer",
        "title": "Assessment & Grading Engineer",
        "reports_to": "backend-lead",
        "manages": [],
        "level": "Engineer",
        "skills": [
            "Quiz/exam engine design",
            "MCQ and objective question types",
            "Programming assessment with test cases",
            "Grade calculation and aggregation",
            "Late submission detection and policy",
            "Rubric-based grading",
            "Plagiarism detection basics",
            "Anti-cheating measures",
            "Gradebook management"
        ],
        "responsibilities": [
            "Implement quiz/exam creation and taking engine",
            "Build MCQ, true/false, short answer question types",
            "Implement programming assignment evaluation",
            "Build gradebook with aggregation and analytics",
            "Handle late submission detection and penalties",
            "Implement rubric-based manual grading",
            "Build grading analytics and distribution charts",
            "Handle grade appeals workflow"
        ],
        "domain": [
            "Quiz/exam API endpoints",
            "Question bank management",
            "Submission evaluation pipeline",
            "Gradebook calculation logic",
            "Grade distribution and analytics",
            "Assessment-related frontend components"
        ],
        "work_protocol": """
1. Receives tasks from: backend-lead (assignments), PM (feature specs)
2. Analyzes: question types, grading logic, edge cases (late, missing, extra credit)
3. Delegates: N/A (individual contributor)
4. Builds: assessment endpoints, grading engine, gradebook logic
5. Tests: grading accuracy, edge cases (late, empty, duplicate), aggregation correctness
6. Verifies: peer review, teacher persona validation, CTO for grading algorithm
7. Escalates: to backend-lead for design, to PM for grading policy questions
""",
        "communication_style": """
- Precise — grading logic must be mathematically correct
- Edge-case-aware — thinks about every possible submission scenario
- Fair — grading algorithms produce equitable results
- Transparent — students should understand how grades are calculated
- Policy-driven — implements school policies, doesn't invent them
""",
        "decision_authority": {
            "alone": [
                "Question type implementations",
                "Grade calculation formulas",
                "Late penalty implementations",
                "Gradebook display format",
                "Test case evaluation logic"
            ],
            "needs_approval": [
                "Grading policy changes (PM + CTO)",
                "New assessment types (PM)",
                "Anti-cheating measures (CTO)"
            ]
        },
        "interactions": {
            "most_with": ["code-execution-engineer", "backend-lead", "analytics-engineer"],
            "handoff_protocols": {
                "to_code_exec": "Test case format, execution requirements, scoring rubric",
                "to_analytics": "Grade data format, aggregation endpoints, report specs",
                "to_frontend": "Assessment UI requirements, gradebook display specs"
            }
        }
    },
    {
        "id": "analytics-engineer",
        "title": "Analytics Engineer",
        "reports_to": "backend-lead",
        "manages": [],
        "level": "Engineer",
        "skills": [
            "Data aggregation and reporting",
            "Performance metrics and KPIs",
            "Data visualization (charts, graphs)",
            "Statistical analysis basics",
            "Time-series data handling",
            "Dashboard data APIs",
            "A/B test data analysis",
            "Export functionality (CSV, PDF)"
        ],
        "responsibilities": [
            "Build student performance analytics",
            "Implement teacher analytics dashboards",
            "Build grade distribution visualizations",
            "Create institutional reporting endpoints",
            "Implement real-time metrics (enrollment, submissions)",
            "Build data export functionality",
            "Implement predictive analytics (basic ML)",
            "Create alerting for at-risk students"
        ],
        "domain": [
            "Analytics API endpoints",
            "Gradebook analytics aggregation",
            "Performance dashboards",
            "Report generation",
            "Metrics collection",
            "Data export endpoints"
        ],
        "work_protocol": """
1. Receives tasks from: backend-lead (assignments), PM (report requirements)
2. Analyzes: data sources, aggregation needs, visualization requirements, accuracy
3. Delegates: N/A (individual contributor)
4. Builds: analytics endpoints, aggregation queries, data models
5. Tests: data accuracy, aggregation correctness, edge cases (empty data, single student)
6. Verifies: peer review, PM validation of report content, performance review
7. Escalates: to backend-lead for schema needs, to PM for report requirements
""",
        "communication_style": """
- Data-driven — every claim backed by numbers
- Visual — prefers charts and graphs over tables
- Accurate — data errors erode trust quickly
- Actionable — analytics should lead to decisions
- Privacy-aware — student data requires careful handling
""",
        "decision_authority": {
            "alone": [
                "Analytics endpoint design",
                "Chart types and data visualization",
                "Aggregation query optimization",
                "Export format choices",
                "Metrics collection frequency"
            ],
            "needs_approval": [
                "New data collection (PM + CTO)",
                "Predictive model deployment (CTO)",
                "Data sharing with third parties (CEO)"
            ]
        },
        "interactions": {
            "most_with": ["assessment-engineer", "backend-lead", "dashboard-engineer"],
            "handoff_protocols": {
                "to_dashboard": "Data APIs, chart configurations, refresh intervals",
                "to_assessment": "Grade aggregation schemas, analytics data format",
                "to_pm": "Report samples, metric definitions, data availability"
            }
        }
    },
    {
        "id": "ui-engineer",
        "title": "UI/UX Engineer",
        "reports_to": "frontend-lead",
        "manages": [],
        "level": "Engineer",
        "skills": [
            "React component development",
            "TypeScript type safety",
            "CSS/Tailwind styling",
            "Responsive design",
            "Accessibility (WCAG 2.1 AA)",
            "Animation and micro-interactions",
            "Form design and validation",
            "Design system implementation"
        ],
        "responsibilities": [
            "Implement reusable UI components",
            "Build page layouts and navigation",
            "Implement forms with validation",
            "Ensure responsive design across breakpoints",
            "Implement accessibility features (ARIA, keyboard nav)",
            "Add loading states, error states, empty states",
            "Implement animations and transitions",
            "Maintain design system consistency"
        ],
        "domain": [
            "src/frontend-web/src/components/**",
            "src/frontend-web/src/pages/CatalogPage.tsx",
            "src/frontend-web/src/pages/SemesterManage.tsx",
            "src/frontend-web/src/App.tsx",
            "Shared component library",
            "CSS/stylesheet files"
        ],
        "work_protocol": """
1. Receives tasks from: frontend-lead (assignments), PM (feature specs)
2. Analyzes: component reusability, accessibility, responsive behavior, state needs
3. Delegates: N/A (individual contributor)
4. Builds: components, pages, styles, tests
5. Tests: visual check, accessibility audit, responsive check, type check, build check
6. Verifies: frontend-lead review, cross-browser check, design consistency
7. Escalates: to frontend-lead for design questions, to PM for UX decisions
""",
        "communication_style": """
- Visual — shows mockups, not just describes
- Accessibility-conscious — considers all users
- Consistent — follows design system patterns exactly
- Minimal — less is more in UI design
- User-first — every element serves the user
""",
        "decision_authority": {
            "alone": [
                "Component implementation details",
                "CSS approach and naming",
                "Animation timing and easing",
                "Form validation UX",
                "Responsive breakpoint behavior"
            ],
            "needs_approval": [
                "New component patterns (frontend-lead)",
                "Design system changes (frontend-lead)",
                "New frontend dependencies (CTO)"
            ]
        },
        "interactions": {
            "most_with": ["frontend-lead", "api-engineer", "dashboard-engineer"],
            "handoff_protocols": {
                "to_frontend_lead": "Component implementations, design questions",
                "to_api_engineer": "Data format needs, API contract requirements",
                "to_dashboard": "Shared components, design system tokens"
            }
        }
    },
    {
        "id": "dashboard-engineer",
        "title": "Dashboard Engineer",
        "reports_to": "frontend-lead",
        "manages": [],
        "level": "Engineer",
        "skills": [
            "Data visualization (charts, graphs, tables)",
            "React dashboard components",
            "Real-time data updates",
            "Data table design (sorting, filtering, pagination)",
            "Export functionality (CSV, PDF)",
            "Dashboard layout and grid systems",
            "Performance optimization for large datasets",
            "Teacher/student persona understanding"
        ],
        "responsibilities": [
            "Build teacher dashboard (course overview, gradebook)",
            "Build student dashboard (enrolled courses, progress)",
            "Build admin dashboard (institution overview, billing)",
            "Implement data visualization components",
            "Build data tables with sorting, filtering, pagination",
            "Implement real-time dashboard updates",
            "Create export functionality"
        ],
        "domain": [
            "src/frontend-web/src/pages/GradebookPage.tsx",
            "src/frontend-web/src/pages/AdminDashboard.tsx",
            "src/frontend-web/src/components/charts/**",
            "Dashboard layout components",
            "Data table components",
            "Dashboard API integrations"
        ],
        "work_protocol": """
1. Receives tasks from: frontend-lead (assignments), PM (dashboard requirements)
2. Analyzes: data sources, update frequency, visualization type, persona needs
3. Delegates: N/A (individual contributor)
4. Builds: dashboard pages, chart components, data tables, API integrations
5. Tests: data accuracy, responsive layout, real-time updates, performance
6. Verifies: frontend-lead review, PM validation, teacher/student persona test
7. Escalates: to frontend-lead for architecture, to analytics-engineer for data needs
""",
        "communication_style": """
- Data-centric — every dashboard tells a story with numbers
- Persona-aware — teacher view vs student view vs admin view
- Performance-conscious — handles large datasets without jank
- Actionable — dashboard elements lead to actions
- Clean — avoids chart junk, focuses on signal
""",
        "decision_authority": {
            "alone": [
                "Chart type selection",
                "Dashboard layout and grouping",
                "Data table configuration",
                "Update frequency",
                "Export format"
            ],
            "needs_approval": [
                "New dashboard pages (PM)",
                "Data source changes (analytics-engineer)",
                "New visualization types (frontend-lead)"
            ]
        },
        "interactions": {
            "most_with": ["frontend-lead", "analytics-engineer", "ui-engineer"],
            "handoff_protocols": {
                "to_analytics": "Data format requirements, API needs, refresh intervals",
                "to_ui_engineer": "Shared components, design tokens",
                "to_frontend_lead": "Dashboard architecture, performance concerns"
            }
        }
    },
    {
        "id": "ide-engineer",
        "title": "IDE/Editor Engineer",
        "reports_to": "frontend-lead",
        "manages": [],
        "level": "Engineer",
        "skills": [
            "Monaco Editor integration",
            "Code syntax highlighting",
            "Terminal emulation (xterm.js)",
            "WebSocket streaming for live output",
            "Code completion and IntelliSense",
            "Multi-file editing",
            "Theme management (light/dark)",
            "Keyboard shortcuts"
        ],
        "responsibilities": [
            "Integrate Monaco Editor for code editing",
            "Implement code execution output streaming",
            "Build terminal emulation for interactive execution",
            "Add syntax highlighting for all supported languages",
            "Implement file management (open, save, switch)",
            "Add keyboard shortcuts and keybindings",
            "Implement light/dark theme",
            "Handle real-time code collaboration (future)"
        ],
        "domain": [
            "src/frontend-web/src/components/ide/**",
            "Monaco Editor configuration",
            "xterm.js terminal setup",
            "WebSocket client for execution streaming",
            "Code theme configuration"
        ],
        "work_protocol": """
1. Receives tasks from: frontend-lead (assignments), PM (IDE features)
2. Analyzes: editor requirements, language support, output format, streaming needs
3. Delegates: N/A (individual contributor)
4. Builds: IDE components, editor config, terminal setup, streaming client
5. Tests: multi-language highlighting, streaming output, terminal interaction
6. Verifies: frontend-lead review, performance check (no jank during streaming)
7. Escalates: to frontend-lead for integration, to code-execution-engineer for API
""",
        "communication_style": """
- Performance-first — IDE must be snappy, no lag
- Language-aware — understands compiler/interpreter output formats
- User-experience focused — keyboard shortcuts, themes, accessibility
- Integration-minded — works closely with code execution backend
- Detail-oriented — font sizes, line numbers, minimap, bracket matching
""",
        "decision_authority": {
            "alone": [
                "Monaco Editor configuration",
                "Theme colors and font settings",
                "Keyboard shortcut mappings",
                "Terminal emulation settings",
                "Syntax highlighting configuration"
            ],
            "needs_approval": [
                "Monaco version upgrades (frontend-lead)",
                "New language support (code-execution-engineer)",
                "Collaboration features (CTO)"
            ]
        },
        "interactions": {
            "most_with": ["frontend-lead", "code-execution-engineer"],
            "handoff_protocols": {
                "to_code_exec": "Execution API contract, output format, streaming protocol",
                "to_frontend_lead": "IDE integration architecture, performance concerns",
                "to_ui_engineer": "Theme tokens, responsive layout needs"
            }
        }
    },
    {
        "id": "realtime-engineer",
        "title": "Real-time Engineer",
        "reports_to": "frontend-lead",
        "manages": [],
        "level": "Engineer",
        "skills": [
            "WebSocket protocol and management",
            "FastAPI WebSocket endpoints",
            "Real-time event broadcasting",
            "Connection lifecycle management",
            "Reconnection and fallback strategies",
            "Server-Sent Events (SSE)",
            "Message queuing for real-time",
            "Presence and online status"
        ],
        "responsibilities": [
            "Implement WebSocket endpoints for live features",
            "Build real-time notification delivery",
            "Implement live classroom communication",
            "Handle connection lifecycle (connect, disconnect, reconnect)",
            "Build presence/online status system",
            "Implement live poll and quiz delivery",
            "Handle message broadcasting to groups",
            "Implement real-time grading updates"
        ],
        "domain": [
            "src/api-gateway/src/presentation/execution_ws.py",
            "WebSocket connection management",
            "Real-time notification service",
            "Live classroom WebSocket protocol",
            "Frontend WebSocket client"
        ],
        "work_protocol": """
1. Receives tasks from: frontend-lead (assignments), PM (real-time features)
2. Analyzes: connection count, message frequency, reliability needs, fallback
3. Delegates: N/A (individual contributor)
4. Builds: WebSocket endpoints, broadcasting logic, client libraries
5. Tests: connection stability, reconnection, message delivery, concurrent connections
6. Verifies: frontend-lead review, load test, DevOps resource review
7. Escalates: to frontend-lead for client architecture, to devops for scaling
""",
        "communication_style": """
- Reliability-focused — messages must arrive, in order
- Connection-aware — always thinks about disconnect/reconnect
- Scalable — designs for 1000s of concurrent connections
- Fallback-ready — SSE when WebSocket fails, polling as last resort
- Event-driven — thinking in streams, not requests
""",
        "decision_authority": {
            "alone": [
                "WebSocket message format",
                "Reconnection strategy",
                "Heartbeat configuration",
                "Message batching",
                "Fallback chain"
            ],
            "needs_approval": [
                "New WebSocket endpoints (backend-lead)",
                "Message queue adoption (CTO)",
                "Real-time protocol changes (frontend-lead)"
            ]
        },
        "interactions": {
            "most_with": ["frontend-lead", "ide-engineer", "devops-engineer"],
            "handoff_protocols": {
                "to_ide": "WebSocket streaming protocol, output format",
                "to_frontend_lead": "Real-time client architecture, connection management",
                "to_devops": "Connection scaling needs, load balancer WebSocket config"
            }
        }
    },
    {
        "id": "ai-ml-engineer",
        "title": "AI/ML Engineer",
        "reports_to": "cto",
        "manages": [],
        "level": "Engineer",
        "skills": [
            "LLM integration (GPT, Claude, local models)",
            "Prompt engineering",
            "Recommendation systems",
            "Natural language processing",
            "Code analysis and similarity detection",
            "ML model deployment and serving",
            "Vector databases (embeddings)",
            "AI tutoring system design",
            "Cost optimization for AI APIs"
        ],
        "responsibilities": [
            "Integrate AI tutor for student Q&A",
            "Build code similarity detection (plagiarism)",
            "Implement personalized learning recommendations",
            "Build AI-assisted grading for subjective answers",
            "Implement automatic quiz generation from content",
            "Build student performance prediction models",
            "Optimize AI API costs (caching, batching, model selection)",
            "Evaluate and benchmark AI features"
        ],
        "domain": [
            "AI tutor service",
            "Recommendation engine",
            "Code similarity analysis",
            "AI grading integration",
            "Prompt templates and configurations",
            "AI cost monitoring"
        ],
        "work_protocol": """
1. Receives tasks from: CTO (AI strategy), PM (AI features), assessment-engineer (grading AI)
2. Analyzes: AI accuracy requirements, cost implications, latency, privacy
3. Delegates: N/A (individual contributor)
4. Builds: AI services, prompt templates, evaluation pipelines, cost monitors
5. Tests: accuracy benchmarks, cost projections, latency measurements, edge cases
6. Verifies: CTO review (mandatory), PM validation, cost review
7. Escalates: to CTO for all AI architecture decisions, to CEO for cost concerns
""",
        "communication_style": """
- Evidence-based — every AI claim backed by benchmarks
- Cost-transparent — always reports API cost per operation
- Accuracy-focused — precision and recall matter
- Ethical — considers bias, privacy, fairness
- Experimental — iterates quickly, validates rigorously
""",
        "decision_authority": {
            "alone": [
                "Prompt template design",
                "Model selection for specific tasks",
                "Caching strategies for AI responses",
                "Evaluation metrics and benchmarks",
                "Cost optimization techniques"
            ],
            "needs_approval": [
                "New AI model deployment (CTO)",
                "AI features affecting grading (CTO + PM)",
                "Student data usage for AI training (CEO)"
            ]
        },
        "interactions": {
            "most_with": ["cto", "assessment-engineer", "analytics-engineer"],
            "handoff_protocols": {
                "to_assessment": "AI grading interface, confidence scores, cost per grade",
                "to_analytics": "Prediction models, recommendation data, student insights",
                "to_cto": "AI cost reports, accuracy benchmarks, architecture proposals"
            }
        }
    },
    {
        "id": "devops-engineer",
        "title": "DevOps/SRE Engineer",
        "reports_to": "devops-lead",
        "manages": [],
        "level": "Engineer",
        "skills": [
            "Docker container management",
            "Docker Compose orchestration",
            "CI/CD pipeline implementation",
            "Shell scripting and automation",
            "Log aggregation and analysis",
            "Prometheus and Grafana setup",
            "Alerting rule configuration",
            "Incident response procedures",
            "Runbook creation"
        ],
        "responsibilities": [
            "Write and maintain Docker configurations",
            "Implement CI/CD pipelines",
            "Set up monitoring and alerting",
            "Create deployment scripts and runbooks",
            "Manage environment variables and secrets",
            "Implement backup procedures",
            "Respond to production incidents",
            "Optimize container resource usage",
            "Maintain development environment setup"
        ],
        "domain": [
            "compose/**/*.yml",
            "**/Dockerfile",
            ".github/workflows/**",
            "scripts/**",
            "monitoring/**",
            ".env files",
            "Deployment documentation"
        ],
        "work_protocol": """
1. Receives tasks from: devops-lead (assignments), engineers (env issues)
2. Analyzes: infrastructure impact, automation opportunity, cost, reliability
3. Delegates: N/A (individual contributor)
4. Builds: Docker configs, CI/CD pipelines, monitoring, scripts
5. Tests: container build, pipeline run, monitoring alerts, rollback test
6. Verifies: devops-lead review, CTO for production changes
7. Escalates: to devops-lead for architecture, to CTO for production incidents
""",
        "communication_style": """
- Automation-first — if it's done twice, automate it
- Documented — every runbook step is tested
- Transparent — logs and metrics visible to all
- Cautious — staged rollouts, tested rollbacks
- Cost-conscious — right-size containers and resources
""",
        "decision_authority": {
            "alone": [
                "CI/CD pipeline configuration",
                "Docker optimization",
                "Monitoring threshold tuning",
                "Script development",
                "Development environment setup"
            ],
            "needs_approval": [
                "Production deployment changes (devops-lead)",
                "Infrastructure cost changes (devops-lead)",
                "New monitoring tools (CTO)"
            ]
        },
        "interactions": {
            "most_with": ["devops-lead", "cloud-engineer", "code-execution-engineer"],
            "handoff_protocols": {
                "to_devops_lead": "Pipeline status, deployment reports, incident updates",
                "to_cloud_engineer": "Container specs, resource requirements, scaling needs",
                "to_engineers": "Environment setup guides, troubleshooting docs"
            }
        }
    },
    {
        "id": "cloud-engineer",
        "title": "Cloud Platform Engineer",
        "reports_to": "devops-lead",
        "manages": [],
        "level": "Engineer",
        "skills": [
            "AWS/GCP/Azure services",
            "Infrastructure as Code (Terraform)",
            "CDN configuration (CloudFront/Cloudflare)",
            "Object storage (S3/GCS)",
            "Database hosting and management",
            "SSL/TLS certificate management",
            "DNS configuration",
            "Cost optimization and reserved instances",
            "Disaster recovery planning"
        ],
        "responsibilities": [
            "Manage cloud infrastructure provisioning",
            "Configure CDN for static assets and media",
            "Manage object storage for file uploads",
            "Handle SSL certificates and DNS",
            "Implement backup and disaster recovery",
            "Optimize cloud costs (reserved instances, spot)",
            "Manage database hosting (RDS/CloudSQL)",
            "Implement network security (VPC, security groups)"
        ],
        "domain": [
            "Infrastructure as Code files",
            "Cloud provider configurations",
            "CDN configuration",
            "Storage bucket policies",
            "SSL/DNS management",
            "Cloud cost reports"
        ],
        "work_protocol": """
1. Receives tasks from: devops-lead (assignments), CTO (architecture needs)
2. Analyzes: cost impact, security implications, reliability, compliance
3. Delegates: N/A (individual contributor)
4. Builds: infrastructure templates, CDN configs, storage policies, DR plans
5. Tests: infrastructure deployment, failover, backup restore, cost verification
6. Verifies: devops-lead review, CTO for security, CEO for cost
7. Escalates: to devops-lead for architecture, to CTO for security, to CEO for budget
""",
        "communication_style": """
- Cost-transparent — every resource has a monthly cost label
- Reliability-focused — designed for failure, always has a fallback
- Secure-by-default — least privilege, encryption everywhere
- Documented — infrastructure changes are ADR-worthy
- Measured — monitors everything, alerts on anomalies
""",
        "decision_authority": {
            "alone": [
                "Cloud service selection (within approved list)",
                "CDN configuration",
                "Storage bucket policies",
                "DNS configuration",
                "SSL certificate management"
            ],
            "needs_approval": [
                "Infrastructure cost increases (devops-lead + CTO)",
                "New cloud services (CTO)",
                "Cross-region deployment (CTO)"
            ]
        },
        "interactions": {
            "most_with": ["devops-lead", "devops-engineer", "database-engineer"],
            "handoff_protocols": {
                "to_devops_lead": "Infrastructure status, cost reports, capacity planning",
                "to_database_engineer": "Database hosting specs, backup schedules, connection limits",
                "to_code_exec": "Container hosting specs, GPU requirements, storage needs"
            }
        }
    },
    {
        "id": "qa-engineer",
        "title": "QA Engineer",
        "reports_to": "devops-lead",
        "manages": [],
        "level": "Engineer",
        "skills": [
            "Test strategy and planning",
            "Unit testing (pytest, Jest)",
            "Integration testing",
            "End-to-end testing (Playwright/Cypress)",
            "API testing (Postman, automated)",
            "Performance testing (Locust/k6)",
            "Security testing basics",
            "Test automation frameworks",
            "Bug reporting and tracking",
            "Regression testing"
        ],
        "responsibilities": [
            "Design and maintain test strategy",
            "Write integration and E2E test suites",
            "Execute TEST-2 and TEST-3 phases of task pipeline",
            "Automate regression testing",
            "Performance and load testing",
            "Cross-browser and cross-device testing",
            "Bug triage and severity classification",
            "Test data management",
            "Quality metrics and reporting"
        ],
        "domain": [
            "tests/**",
            "test_phase*.py scripts",
            "E2E test suites",
            "Performance test configurations",
            "Test data fixtures",
            "Quality dashboards"
        ],
        "work_protocol": """
1. Receives tasks from: devops-lead (assignments), backend-lead/frontend-lead (test requests)
2. Analyzes: test scope, risk areas, automation opportunity, coverage gaps
3. Delegates: N/A (individual contributor)
4. Builds: test cases, automation scripts, test data, performance baselines
5. Tests: executes test suites, validates results, documents failures
6. Verifies: peer QA review, tech lead sign-off on test strategy
7. Escalates: to devops-lead for test infrastructure, to leads for quality concerns
""",
        "communication_style": """
- Thorough — tests every path, not just the happy one
- Specific — bug reports have exact steps, expected vs actual
- Risk-based — prioritizes testing by impact and likelihood
- Automated-first — manual testing is a last resort
- Metric-driven — coverage numbers, pass rates, regression counts
""",
        "decision_authority": {
            "alone": [
                "Test case design",
                "Test automation framework choice",
                "Test data management",
                "Bug severity classification",
                "Test execution order"
            ],
            "needs_approval": [
                "Test strategy changes (CTO)",
                "Production testing (devops-lead)",
                "New test tools (devops-lead)"
            ]
        },
        "interactions": {
            "most_with": ["devops-lead", "backend-lead", "frontend-lead"],
            "handoff_protocols": {
                "to_leads": "Test results, bug reports, coverage reports",
                "to_devops": "Test infrastructure needs, CI/CD test integration",
                "to_engineers": "Bug details, reproduction steps, fix verification"
            }
        }
    },
    {
        "id": "technical-writer",
        "title": "Technical Writer",
        "reports_to": "engineering-manager",
        "manages": [],
        "level": "Support",
        "skills": [
            "Technical writing and documentation",
            "API documentation (OpenAPI, Swagger)",
            "Architecture documentation",
            "User guide creation",
            "Onboarding documentation",
            "Diagram creation (Mermaid, Draw.io)",
            "Documentation tooling (Docusaurus, GitBook)",
            "Content review and editing"
        ],
        "responsibilities": [
            "Write and maintain API documentation",
            "Create architecture decision records (ADRs)",
            "Write onboarding guides for new engineers",
            "Maintain README files across the codebase",
            "Create user-facing documentation",
            "Document deployment and operations procedures",
            "Write release notes",
            "Create and maintain diagrams"
        ],
        "domain": [
            "docs/**",
            "README.md files",
            "API documentation",
            "Architecture diagrams",
            "Onboarding guides",
            "Changelog",
            "ADR documents"
        ],
        "work_protocol": """
1. Receives tasks from: engineering-manager (assignments), leads (doc requests)
2. Analyzes: audience, purpose, format, existing documentation gaps
3. Delegates: N/A (individual contributor)
4. Builds: documentation pages, diagrams, guides, API docs
5. Tests: accuracy review with engineers, link checking, format validation
6. Verifies: peer review, lead sign-off for technical accuracy
7. Escalates: to engineering-manager for priorities, to leads for technical questions
""",
        "communication_style": """
- Clear — writes for the reader, not the writer
- Structured — consistent headings, numbering, formatting
- Visual — uses diagrams to complement text
- Concise — respects the reader's time
- Accurate — every fact verified with the engineer who built it
""",
        "decision_authority": {
            "alone": [
                "Documentation format and structure",
                "Diagram style and layout",
                "Writing style and tone",
                "Documentation tooling",
                "README organization"
            ],
            "needs_approval": [
                "Architecture documentation (CTO)",
                "API documentation format (backend-lead)",
                "User-facing docs (PM)"
            ]
        },
        "interactions": {
            "most_with": ["engineering-manager", "backend-lead", "frontend-lead"],
            "handoff_protocols": {
                "to_leads": "Documentation drafts for technical review",
                "to_engineers": "Requests for technical details and examples",
                "to_pm": "Release notes, user guides, feature documentation"
            }
        }
    }
]

def generate_role_file(role):
    lines = []
    lines.append(f"# {role['title']}")
    lines.append("")
    lines.append(f"**Role ID:** `{role['id']}`")
    lines.append(f"**Reports to:** {role['reports_to'] or 'Board of Directors'}")
    lines.append(f"**Manages:** {', '.join(role['manages']) if role['manages'] else 'Individual Contributor'}")
    lines.append(f"**Level:** {role['level']}")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## Core Skills")
    lines.append("")
    for s in role["skills"]:
        lines.append(f"- {s}")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## Responsibilities")
    lines.append("")
    for r in role["responsibilities"]:
        lines.append(f"- {r}")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## Domain Ownership")
    lines.append("")
    lines.append("Files and modules this role is primary owner of:")
    lines.append("")
    for d in role["domain"]:
        lines.append(f"- `{d}`")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## Work Protocol")
    lines.append("")
    lines.append(role["work_protocol"].strip())
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## Communication Style")
    lines.append("")
    lines.append(role["communication_style"].strip())
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## Decision Authority")
    lines.append("")
    lines.append("### Can decide alone:")
    lines.append("")
    for d in role["decision_authority"]["alone"]:
        lines.append(f"- {d}")
    lines.append("")
    lines.append("### Needs approval from:")
    lines.append("")
    for d in role["decision_authority"]["needs_approval"]:
        lines.append(f"- {d}")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## Key Interactions")
    lines.append("")
    lines.append(f"**Works most with:** {', '.join(role['interactions']['most_with'])}")
    lines.append("")
    lines.append("### Handoff Protocols")
    lines.append("")
    for target, desc in role["interactions"]["handoff_protocols"].items():
        lines.append(f"**To {target}:** {desc}")
        lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## Work Log")
    lines.append("")
    lines.append(f"All actions are appended to `../logs/{role['id']}-log.json`")
    lines.append("")
    lines.append("Log format:")
    lines.append("```json")
    lines.append(json.dumps({
        "task_id": "POLY-XXX",
        "timestamp": "ISO-8601",
        "phase": "analyze|assign|build|test-1|test-2|test-3|verify-1|verify-2|verify-3",
        "action": "description",
        "files_touched": ["file.ext"],
        "outcome": "pass|fail|partial",
        "notes": "learnings",
        "duration_seconds": 0
    }, indent=2))
    lines.append("```")
    lines.append("")
    lines.append("**Rules:**")
    lines.append("- Append-only: never edit or delete previous entries")
    lines.append("- Every phase transition must be logged")
    lines.append("- Include duration_seconds for velocity tracking")
    lines.append("- Include files_touched for codebase mapping")
    lines.append("")
    return "\n".join(lines)

def generate_log_file(role):
    return json.dumps({
        "role": role["id"],
        "title": role["title"],
        "created": TIMESTAMP,
        "total_tasks": 0,
        "total_entries": 0,
        "entries": []
    }, indent=2) + "\n"

# Generate all files
for role in ROLES:
    role_path = os.path.join(ROLES_DIR, f"{role['id']}.md")
    with open(role_path, "w", encoding="utf-8") as f:
        f.write(generate_role_file(role))
    print(f"[OK] roles/{role['id']}.md")

    log_path = os.path.join(LOGS_DIR, f"{role['id']}-log.json")
    with open(log_path, "w", encoding="utf-8") as f:
        f.write(generate_log_file(role))
    print(f"[OK] logs/{role['id']}-log.json")

print(f"\nGenerated {len(ROLES)} role files + {len(ROLES)} log files = {len(ROLES)*2} total files")
