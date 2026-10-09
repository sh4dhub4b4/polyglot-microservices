# Multi-Tenancy Architecture Strategy

## Overview
This document outlines the multi-tenancy strategy for the EdTech SaaS platform, specifically how tenant data (Universities and Organizations) is isolated, managed, and secured.

## 1. Tenancy Model
We are adopting a **Logical Isolation (Shared Database, Shared Schema)** approach, implemented via **Row-Level Security (RLS)** in PostgreSQL. 

### Why Logical Isolation?
- **Scalability**: Can handle thousands of university tenants without the overhead of provisioning thousands of database schemas or instances.
- **Maintainability**: Schema migrations are applied once across the entire database.
- **Cost-Efficiency**: Maximizes resource utilization of the database tier.

## 2. Tenant Identification
- Every tenant (University/Organization) is assigned a globally unique `tenant_id` using **UUIDv7** (time-ordered, DB index friendly).
- Every tenant-scoped table MUST include a `tenant_id` column.
- The `tenant_id` must be part of the primary key or a composite index to ensure optimal query performance.

## 3. Data Isolation Enforcement
### PostgreSQL Row-Level Security (RLS)
- RLS policies will be strictly enforced at the database level.
- The application layer (microservices) will set a session variable (e.g., `SET app.current_tenant_id = '...'`) at the start of every transaction based on the authenticated context.
- Database policies will ensure queries automatically filter by the current session's `tenant_id`.
  
### Application-Layer Guardrails
- Object Relational Mappers (ORMs) / Query Builders must have global scopes/filters applied by default to inject the `tenant_id` into all `WHERE` clauses as a defense-in-depth measure.

## 4. Cross-Tenant Data & Shared Resources
- Global configuration and shared resources (e.g., standard curricula, global taxonomies) will reside in tenant-agnostic tables (lacking a `tenant_id` or having a specific `is_global` flag).
- Tenant-specific overrides of global templates will be supported via a shadowing pattern.

## 5. Storage and Media Isolation
- Cloud Storage (e.g., AWS S3, Google Cloud Storage) will use a hierarchical folder structure: `/tenants/{tenant_id}/...`
- IAM policies or pre-signed URLs will enforce access control to ensure a user can only access blobs belonging to their `tenant_id`.

## 6. Backup & Compliance
- Regular full-database backups will be maintained.
- For tenants requiring strict compliance (e.g., data residency, physical isolation), an enterprise tier will offer a **Database-per-Tenant** or **Dedicated Cluster** deployment model. The application architecture must remain flexible enough to route connections to tenant-specific databases when configured.
