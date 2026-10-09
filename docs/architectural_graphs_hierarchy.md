# Architectural Graph Hierarchy: Polyglot Microservices Platform

This document breaks down the Core Parts into top-level to bottom-level (leaf node) graphs, and then provides separate detailed graphs for critical leaf nodes, following max industry standards.

---

## 🏛️ CORE PART 1: Classroom Actions (Top-Level to Bottom-Level)

```mermaid
graph TD
    C1[Core 1: Classroom Actions] --> CM[Course Management]
    C1 --> AG[Assignments & Grading]
    C1 --> LE[Live Environments]

    CM --> R[Resources & Files]
    CM --> A[Announcements]
    CM --> EN[Enrollment & RBAC]

    AG --> TD[Task Distribution]
    AG --> AUTO[Auto-Grader Pipeline]
    AG --> MR[Manual Teacher Review]

    LE --> NB[Jupyter-style Notebooks]
    LE --> ME[Monitored Exam Workspace]
```

### 🔍 Leaf Node Deep-Dive: `Auto-Grader Pipeline`
```mermaid
flowchart LR
    Submit[Student Submits Code] --> Val[Auth & Rate Limit]
    Val --> Fetch[Fetch Hidden Test Cases]
    Fetch --> Exec[Route to Sandbox]
    Exec --> Match[I/O Matching / AST Parse]
    Match --> Res[Save Result to DB]
    Res --> Stream[WebSocket Update to UI]
```

### 🔍 Leaf Node Deep-Dive: `Monitored Exam Workspace`
```mermaid
flowchart TD
    MEW[Monitored Exam Workspace] --> Pre[1. Pre-Exam State]
    MEW --> Dur[2. Active Execution State]
    MEW --> Post[3. Post-Exam State]

    Pre --> ID[Verify Identity & JWT]
    Pre --> Lock[Lockdown Browser / Fullscreen]

    Dur --> Ed[Restricted Monaco Editor]
    Dur --> Run[Execute via WASM only]
    Dur --> Track[Tab-Switching / Copy-Paste Tracker]

    Post --> Agg[Aggregate Session Logs]
    Post --> Final[Trigger Final Grading]
```

---

## 🛠️ CORE PART 2: Dev Workspace (Top-Level to Bottom-Level)

```mermaid
graph TD
    C2[Core 2: Dev Workspace] --> UI[Workspace UI / IDE]
    C2 --> PM[Project & State Management]
    C2 --> EX[Execution Engine Layer]

    UI --> ED[Monaco Code Editor]
    UI --> FE[File Explorer UI]
    UI --> TERM[xterm.js Terminal]

    PM --> GH[GitHub Integration / Sync]
    PM --> PS[Persistent Cloud Storage Volume]
    PM --> LS[Local / Ephemeral State]

    EX --> WR[WASM Client-Side Router]
    EX --> GW[API Gateway / Auth Router]
    EX --> K8S[K8s Cloud Sandbox Pods]
```

### 🔍 Leaf Node Deep-Dive: `Execution Engine Layer (Hybrid Model)`
```mermaid
flowchart TD
    Client[Client Action: Run Code] --> Auth[OAuth2 Validation]
    Auth --> Router{Task Weight Router}
    
    Router -- Lightweight / Standard --> WASM[Local Browser WASM Engine]
    
    Router -- ML / GPU / Heavy --> AGW[API Gateway]
    AGW --> Redis[(Redis Queue)]
    Redis --> Orch[Environment Orchestrator]
    Orch --> Pod[Pre-Warmed C++ Sandbox Pod]
    
    WASM --> Term[Stream to Terminal]
    Pod -->|WebSocket| Term
```

---

## 🏆 CORE PART 3: Events / Competition Organizer (Top-Level to Bottom-Level)

```mermaid
graph TD
    C3[Core 3: Events Organizer] --> OS[Online Seminars]
    C3 --> CP[Competitive Programming]
    C3 --> CTF[Capture The Flag]

    OS --> V[Video/Audio Stream]
    OS --> C[Live Chat]

    CP --> SB[Real-time Scoreboard]
    CP --> Sub[Submission Queue]

    CTF --> CH[Challenge Vault]
    CTF --> INF[Dynamic Target Infrastructure]
```

### 🔍 Leaf Node Deep-Dive: `Dynamic Target Infrastructure (CTF)`
```mermaid
flowchart LR
    Start[Student Starts Challenge] --> Req[Request Vulnerable Target]
    Req --> K8S[K8s API Call]
    K8S --> IsoPod[Provision Isolated Pod]
    IsoPod --> IP[Assign Private IP]
    IP --> VPN[Student connects via VPN/Web Proxy]
```
