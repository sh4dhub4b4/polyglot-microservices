---
domain: platform-observability
name: platform-observability-security-matrix
pillar: 4
status: production-ready
description: "Full Platform Observability, Prometheus Metrics & Tamper-Evident Security Audit Matrix"
routes:
  - path: /admin
    role: admin
    description: "University administrative management and compute credit controls"
  - path: /admin/monitoring
    role: admin
    description: "Operations & Research Computing Center: Golden signals, Prometheus SLO alerts, audit ledger"
  - path: /metrics
    role: system
    description: "Prometheus scraping endpoint"
database_tables:
  - audit_logs
  - billing_transactions
  - tenants
dependencies:
  - src/api-gateway/src/presentation/metrics_router.py
  - src/api-gateway/src/presentation/audit_router.py
  - docker/obs/prometheus.yml
  - docker/obs/alerts.yml
tools_provided:
  - prometheus_metric_exporter
  - immutable_audit_logger
  - tenant_compute_meter
---

# Pillar 4: Observability, Metrics & Security Audit Matrix

## 1. Overview
The **Observability & Audit Subsystem** provides institutional governance, security auditing, and cloud infrastructure telemetry.

## 2. Key Subsystems
- **Golden Signals & Cluster Health**: Active sandboxes, pre-warmed pod counts, P99 grader compilation latency, error rates.
- **Prometheus Scraper Pipeline**: Pulls metrics from `/metrics` every 10 seconds into Prometheus TSDB (Port 9090) with Grafana dashboards (Port 3000).
- **SLO Alert Rules**: Four critical alert rules evaluated continuously (`PrewarmedPodPoolExhaustion`, `HighGraderTimeoutRate`, `TenantCreditDepleted`, `ExamAntiCheatStrikeSpike`).
- **Academic & Exam Audit Ledger**: Immutable, time-ordered audit records capturing exam window-blur strikes, faculty grade overrides, and tenant credit allocations.
