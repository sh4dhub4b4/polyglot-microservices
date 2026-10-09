# MVP vs. Future Scope Matrix

This document outlines the priority matrix for the Polyglot EdTech Platform, categorizing features into Must-Have (MVP), Should-Have (Fast Follow), Could-Have (V2), and Won't-Have.

## 1. Authentication & Multi-Tenancy
| Feature | Phase | Description |
| :--- | :--- | :--- |
| Tenant Onboarding (SuperAdmin) | **MVP** | Manual creation of new tenants by SuperAdmin. |
| Role-Based Access Control (RBAC) | **MVP** | Student, Instructor, Tenant Admin roles. |
| JWT Authentication | **MVP** | Secure stateless authentication. |
| Self-Serve Tenant Signup | Fast Follow | Automated provisioning via Stripe checkout. |
| Single Sign-On (SAML/SSO) | V2 | Enterprise SSO for University tenants. |

## 2. Interactive Workspace
| Feature | Phase | Description |
| :--- | :--- | :--- |
| Monaco Code Editor Integration | **MVP** | Core editing experience (syntax highlighting). |
| xterm.js Terminal | **MVP** | Real-time terminal output streaming. |
| Multi-file Support | Fast Follow | Directory tree and multiple file editing. |
| Real-time Collaboration | V2 | Google Docs-style multi-player cursor editing. |

## 3. Code Execution Engine
| Feature | Phase | Description |
| :--- | :--- | :--- |
| Python & JavaScript Support | **MVP** | Server-side isolated execution. |
| C++ & Rust Support | **MVP** | Server-side compilation and execution. |
| WASM Client-side Execution | Fast Follow | Offloading execution to the browser to save compute. |
| Long-running Services | V2 | Allowing students to host full-stack web apps. |
| GPU Instances | V2 | AI/ML course execution environments. |

## 4. Course Management & Analytics
| Feature | Phase | Description |
| :--- | :--- | :--- |
| Create/Edit Tasks | **MVP** | Instructors can define coding tasks and test cases. |
| Automated Grading | **MVP** | Unit tests run against student code to determine Pass/Fail. |
| Basic Progress Dashboard | **MVP** | Instructor view of student completion status. |
| Advanced Analytics | Fast Follow | Heatmaps, time-to-completion, error rate analysis. |
| Plagiarism Detection | V2 | AST-based code similarity checking. |

## 5. Billing & Infrastructure
| Feature | Phase | Description |
| :--- | :--- | :--- |
| Tiered SaaS Billing | **MVP** | Integration with Stripe for monthly subscriptions. |
| Basic Resource Quotas | **MVP** | Hard limits on execution time and memory per tenant. |
| Usage-based Billing | Fast Follow | Charging for excess compute hours. |
