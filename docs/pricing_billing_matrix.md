# Pricing & Billing Matrix

The Polyglot EdTech Platform utilizes a **B2B SaaS Hybrid Pricing Model** combining tiered subscriptions with usage-based ceilings to protect infrastructure costs.

## 1. Pricing Tiers

| Feature/Metric | Starter (Bootstrapped) | Pro (Scaling Academy) | Enterprise (University/District) |
| :--- | :--- | :--- | :--- |
| **Target Audience** | Freelance Instructors, Small Cohorts | Mid-sized Bootcamps, Coding Schools | Large Universities, Global EdTechs |
| **Base Price** | $99 / month | $499 / month | Custom Pricing (Starting $2,000/mo) |
| **Included Active Learners** | Up to 50 | Up to 500 | Unlimited |
| **Cost per Additional Learner**| $5 / learner / month | $2 / learner / month | Volume Discounted |
| **Compute Hours Included** | 500 hours / month | 5,000 hours / month | Custom / Dedicated Nodes |
| **Overage Compute Cost** | $0.05 / hour | $0.03 / hour | Negotiated |
| **White-labeling** | No (Powered by Polyglot) | Yes (Logo & Colors) | Custom Domain + Full White-label |
| **SSO Integration** | No | Google/GitHub OAuth | Enterprise SAML/SSO |
| **Support SLA** | Community / Email (48h) | Priority Email (24h) | 24/7 Dedicated Account Manager |
| **Analytics** | Basic Progress | Advanced + Exportable Reports | Custom BI Integration |

## 2. Billing Architecture (Stripe Integration)
*   **Stripe Customers:** Mapped 1:1 with `Tenants`.
*   **Subscriptions:** Handled via Stripe Subscriptions with metered usage.
*   **Usage Reporting:** The backend microservices aggregate compute hours (time spent executing code) and report to Stripe Metered Billing API daily.

## 3. Cost Control & Safeguards
To prevent abuse (e.g., cryptomining or infinite loops) and runaway infrastructure costs:
*   **Execution Timeouts:** Default 10-second timeout on all script executions.
*   **Resource Limits:** Max 256MB RAM and 0.5 vCPU per isolated container execution.
*   **Network Egress:** Blocked by default in the execution sandbox; strictly allowed only for specific external API testing lessons.
*   **Auto-Suspension:** If a tenant exceeds 200% of their compute limit without a valid payment method, execution privileges are temporarily suspended (read-only mode).
