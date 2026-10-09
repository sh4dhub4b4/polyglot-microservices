# CI/CD Pipeline Specification

## Overview
This document outlines the Continuous Integration and Continuous Deployment (CI/CD) pipelines for the Polyglot Microservices Platform. Our strategy leverages GitHub Actions to automate testing, building, and deploying the platform across our environments (Staging and Production). 

## Environments
1. **Staging**: `staging.polyglot-platform.internal`
   - Trigger: Commits and PR merges to the `main` branch.
   - Purpose: Integration testing, UAT, and verifying Helm chart deployments.
2. **Production**: `app.polyglot-platform.com`
   - Trigger: GitHub Releases (Semantic Version tags e.g., `v1.2.0`).
   - Purpose: Live student and instructor traffic.

## Pipeline Architecture

The pipeline consists of three main workflows:
1. **Continuous Integration (PR Checks)**
2. **Staging Deployment (Continuous Delivery)**
3. **Production Deployment (Manual / Tagged Release)**

### 1. Continuous Integration (CI) Workflow
**Trigger**: `pull_request` against `main`
**Jobs**:
- **Lint & Format**: Runs standard linters (ESLint, Flake8/Black, clang-format).
- **Unit Testing**: Runs Pytest (Backend), Jest (Frontend), and Catch2/GTest (C++ Engine).
- **Security Scan**: 
  - SonarQube for static application security testing (SAST).
  - Trivy for container vulnerability scanning (for base Docker images).
- **Build Verification**: Builds Docker images locally to ensure no build-time errors.

### 2. Staging Deployment Workflow
**Trigger**: `push` to `main`
**Jobs**:
- **Build & Push**: Builds the Frontend, FastAPI Backend, and Sandbox Worker images, pushing them to GitHub Container Registry (ghcr.io) tagged with the commit SHA (`sha-<hash>`).
- **Helm Chart Update**: Packages the Helm charts and pushes them to our internal chart repository.
- **Deploy to Staging**:
  - Authenticates with the Staging Kubernetes Cluster via OIDC.
  - Runs `helm upgrade --install` with the new image tags and Staging `values.yaml`.
- **E2E Testing**: Runs Playwright or Cypress tests against the Staging environment.

### 3. Production Deployment Workflow
**Trigger**: `release` created (published)
**Jobs**:
- **Build & Push**: Builds and pushes Docker images tagged with the Release tag (e.g., `v1.2.0`) to GHCR.
- **Deploy to Production**: 
  - Requires manual approval from the Infrastructure & Security Squad.
  - Authenticates with Production K8s Cluster.
  - Runs `helm upgrade --install` using Production `values.yaml` (which includes stricter ResourceQuotas and higher replica counts).
- **Smoke Tests**: Runs minimal critical path tests to ensure the platform is healthy.

## Observability & Rollbacks
- **Prometheus/Grafana Annotations**: Every deployment adds an annotation to Grafana so we can correlate metrics spikes (e.g., student submission bursts) with recent releases.
- **Rollback Strategy**: If post-deployment smoke tests fail or if Prometheus alert rules fire (e.g., High 5xx error rates) within 5 minutes of deployment, the pipeline automatically triggers a `helm rollback` to the previous revision.
