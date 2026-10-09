# Compliance & Security Policy

This document outlines the security architecture and compliance measures for the Polyglot EdTech Platform, with a strict focus on protecting student PII, securing code execution, and meeting GDPR/SOC2 standards.

## 1. Regulatory Compliance Frameworks

### 1.1 GDPR (General Data Protection Regulation)
*   **Data Minimization:** We collect only essential student data (Name, Email, Institutional ID).
*   **Right to Erasure (Right to be Forgotten):** Tenant Admins have tools to execute hard deletes of student records and associated code artifacts. Upon tenant subscription cancellation, all associated data is purged within 30 days.
*   **Data Residency:** Tenants can select their primary data region (e.g., EU-Central for European clients, US-East for American clients) during onboarding to ensure data does not leave the required jurisdiction.
*   **Consent Management:** Built-in configurable consent banners for tracking and cookies.

### 1.2 SOC 2 Type II Readiness
*   **Logical Access Controls:** Strict RBAC. All administrative access requires MFA and is routed through a VPN/Bastion host.
*   **Audit Logging:** Every critical action (tenant creation, user deletion, configuration changes) is logged immutably with timestamp, actor ID, and IP address.
*   **Change Management:** All code deployments go through mandatory CI/CD pipelines, automated SAST/DAST scanning, and peer review.
*   **Incident Response Plan:** Defined SLAs for security breach notifications (within 24 hours to affected tenants).

### 1.3 FERPA / COPPA (If applicable for K-12)
*   For K-12 tenants, the platform supports anonymized student accounts (e.g., "Student #412") where the institution retains the PII mapping, ensuring no minor data is held in plaintext by the platform.

## 2. Platform Security Architecture

### 2.1 Multi-Tenant Data Isolation
*   **Database Level:** PostgreSQL Row-Level Security (RLS) guarantees that queries explicitly require a `tenant_id` context. Alternatively, strict schema-per-tenant isolation for enterprise tiers.
*   **Storage Level:** AWS S3 / Cloud Storage buckets are partitioned by tenant, utilizing strict IAM policies to prevent cross-tenant object access.

### 2.2 Secure Code Execution (The Sandbox)
Executing untrusted code from users is the highest risk vector.
*   **Container Isolation:** Code is executed within ephemeral Docker/containerd instances running on locked-down Kubernetes nodes (e.g., using gVisor or Firecracker microVMs for strict kernel isolation).
*   **Network Blackholing:** Execution containers have `network=none` or strictly controlled egress via NetworkPolicies to prevent lateral movement, scanning of the internal VPC, or outbound DDoS participation.
*   **Resource Quotas:** Cgroups enforce hard limits on CPU, Memory, and PIDs (preventing fork bombs).
*   **Read-Only Filesystems:** The root filesystem of the execution container is read-only, with only a specific `/workspace` directory mounted as writable.

### 2.3 Data Encryption
*   **In Transit:** All traffic is enforced over TLS 1.3. WebSockets are secured via WSS.
*   **At Rest:** All databases and object storage are encrypted at rest using AES-256 (AWS KMS or equivalent). Passwords are hashed using Argon2 or bcrypt.

## 3. Vulnerability Management
*   Regular automated dependency scanning (e.g., Dependabot/Snyk).
*   Quarterly external penetration testing focusing on sandbox escape vulnerabilities and cross-tenant data access.
*   Bug Bounty program for responsible disclosure.
