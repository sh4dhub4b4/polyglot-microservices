# Organization Landlord: University Admin (Enterprise)

**Target:** University IT Departments and Chief Technology Officers (CTOs).

## Core Responsibilities
The UniAdmin is responsible for the financial and infrastructural health of the university's presence on the Polyglot platform. They do not grade assignments, but they manage the budgets that make execution possible.

## Key Features & Tools
- **Compute Budget Allocation:** Distribute monthly Compute Credits across departments (e.g., $2000 to CSE, $500 to EEE).
- **Namespace Quota Management:** Work with Platform DevOps to establish hard Kubernetes `ResourceQuotas` for their university's isolated namespace (`namespace: uni-bracu`), preventing rogue faculty members from crashing the allocation.
- **Financial Analytics:** View real-time burn rates (CapEx/OpEx).
- **AI-Driven Routing Override:** Ability to force a department into "WASM-Only Mode" if they exceed their budget mid-semester, ensuring students can still code locally without incurring cloud costs.

## Financial Analyst & FP&A View
From a unit economics standpoint, the UniAdmin is the primary payer. The Polyglot platform sells "Predictability". By offering a flat $10,000/yr Enterprise tier and strictly enforcing quotas, both the platform and the UniAdmin maintain perfect gross margin stability.
