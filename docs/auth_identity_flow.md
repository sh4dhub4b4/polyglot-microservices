# Authentication and Identity Flow

## Overview
This document details the authentication and Role-Based Access Control (RBAC) strategy for the EdTech SaaS platform, focusing on OAuth2 flows, tenant context resolution, and authorization.

## 1. Identity Provider (IdP)
We will utilize a centralized Identity Provider (e.g., Keycloak or Auth0) to manage user identities, credentials, and SSO (Single Sign-On). 

### Key Capabilities:
- **SSO Integration**: Support for SAML/OIDC to allow Universities to connect their own Active Directory / Entra ID / Google Workspace.
- **Multi-Factor Authentication (MFA)**: Enforced based on tenant security policies.

## 2. Authentication Flow (OAuth 2.0 / OIDC)
We will use the **Authorization Code Flow with PKCE** for all front-end clients (Web and Mobile).

1. **Initiation**: User navigates to the app and clicks "Login".
2. **Redirection**: App redirects user to the IdP authorization endpoint.
3. **Authentication**: User logs in (via SSO or local credentials). The IdP resolves the user's primary `tenant_id`.
4. **Token Issuance**: IdP returns an Authorization Code to the app, which exchanges it for an `access_token` (JWT), `id_token`, and `refresh_token`.
5. **API Requests**: The front-end attaches the `access_token` in the `Authorization: Bearer <token>` header for all API calls to the backend microservices.

## 3. JWT Token Structure and Claims
The `access_token` must be a self-contained JSON Web Token (JWT) containing essential context to avoid constant database lookups at the API Gateway layer.

**Custom Claims:**
- `tid`: The `tenant_id` the user is currently operating under.
- `roles`: An array of RBAC roles assigned to the user within this tenant.
- `uid`: The unique user ID.

*Note: If a user belongs to multiple tenants (e.g., a visiting professor), the token must reflect the currently active tenant session. Switching tenants requires requesting a new token with the target tenant's scope.*

## 4. Role-Based Access Control (RBAC)
Authorization is decoupled into standard roles.

### Core Roles
- **Tenant_Admin**: Full configuration access for the University (billing, SSO setup, global policies).
- **Instructor**: Can create courses, grade assignments, and manage enrolled students.
- **Student**: Read-only access to enrolled courses, ability to submit assignments.
- **Platform_SuperAdmin**: Cross-tenant visibility for system operations and support (restricted to internal staff).

### Permission Resolution
1. **API Gateway**: Validates the JWT signature and expiration. Rate limits based on `tenant_id` and `uid`.
2. **Microservice**: Extracts `tid` and `roles` from the JWT. 
3. **Policy Enforcement**: The microservice checks if the endpoint's required permissions are satisfied by the user's `roles`. 
4. **Data Access**: The `tid` is passed to the database layer to enforce Row-Level Security (RLS).

## 5. Machine-to-Machine (M2M) Authentication
- Backend microservices communicating with each other will use the **Client Credentials Flow** to obtain M2M tokens.
- Services will pass the original user's JWT forward (Token Relay) to preserve tenant context across service boundaries.
