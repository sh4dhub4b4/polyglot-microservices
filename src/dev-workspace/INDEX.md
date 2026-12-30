---
domain: dev-workspace
name: dev-code-workspace
pillar: 2
status: production-ready
description: "High-density Cloud IDE & Code Workspace (VS Code / Monaco / WASM hybrid)"
routes:
  - path: /workspace
    role: all
    description: "Multi-pane responsive IDE layout"
database_tables:
  - pod_catalog
  - custom_pod_environments
dependencies:
  - src/api-gateway/src/presentation/execution_ws.py
  - src/api-gateway/src/use_cases/wasm_router.py
  - src/api-gateway/src/use_cases/local_executor.py
tools_provided:
  - browser_wasm_compiler
  - sandboxed_k8s_executor
---

# Pillar 2: Dev Code-Workspace

## 1. Overview
The **Dev Code-Workspace** is a 3-pane responsive programming environment designed for university computer science laboratories.

## 2. Key Subsystems
- **Activity Bar & File Tree**: 48px tactile left activity bar with Explorer, Search, Git status, and Collapsible File Tree.
- **Monaco Code Editor**: Multi-tab support, syntax highlighting across 8+ languages (C++, Python, Rust, Go, Java, C#, WASM), line/col telemetry.
- **Hybrid Execution Switcher**:
  - `Browser WASM (Instant/Free)`: Zero server cost execution for introductory programming labs.
  - `Isolated K8s Sandbox Pod`: Hardened zero-trust Linux container for systems programming, networking, and kernel modules.
- **Terminal Panel**: xterm.js terminal emulator with real-time WebSocket stdin/stdout streaming and exit code badges.
