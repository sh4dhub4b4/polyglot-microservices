# API Sequence Diagram: Code Execution WebSocket Flow

This document outlines the step-by-step visual timeline for code execution processes occurring over WebSocket connections. It highlights the interactions between the client, API gateway, task queue, execution workers, and the C++ sandbox engine.

```mermaid
sequenceDiagram
    autonumber
    actor Client as Candidate Client
    participant API as FastAPI WS Gateway
    participant Redis as Redis Pub/Sub & Queue
    participant Worker as Execution Worker
    participant Sandbox as C++ Sandbox Engine
    participant DB as PostgreSQL DB

    Note over Client, DB: Connection & Authentication
    Client->>API: 1. Connect WebSocket (Auth Token, Exam ID)
    API->>DB: 2. Validate Token & Exam Status
    DB-->>API: 3. Validation Success
    API-->>Client: 4. Connection Established (ACK)

    Note over Client, DB: Code Execution Flow
    Client->>API: 5. Send Code Execution Request (Language, Source Code, Inputs)
    API->>API: 6. Sanitize Input & Check Rate Limits
    API->>Redis: 7. Enqueue Execution Task
    API-->>Client: 8. Acknowledge Receipt (Task ID = Pending)

    Redis->>Worker: 9. Pop Execution Task
    Worker->>Sandbox: 10. Provision Isolated Sandbox (cgroups, namespaces)
    Worker->>Sandbox: 11. Inject Code & Standard Input
    
    activate Sandbox
    Sandbox->>Sandbox: 12. Compile Code (if applicable)
    Sandbox->>Sandbox: 13. Execute Code (Enforce CPU/Memory/Time Limits)
    Sandbox-->>Worker: 14. Return Output (stdout/stderr) & Resource Usage
    deactivate Sandbox

    Worker->>DB: 15. Persist Execution Results (Logs, Status, Metrics)
    Worker->>Redis: 16. Publish Result Event (Task ID, Payload)
    Redis->>API: 17. Subscribe to Result Event
    API-->>Client: 18. Send Execution Result (WebSocket Message)
    
    Note over Client, DB: Disconnection
    Client->>API: 19. Disconnect WebSocket
    API->>DB: 20. Update Session Status
    API-->>Client: 21. Connection Closed
```

## Description of Components

1. **Candidate Client**: The frontend interface where the user writes and submits code.
2. **FastAPI WS Gateway**: The WebSocket server handling real-time, bi-directional communication, authentication, and payload validation.
3. **Redis Pub/Sub & Queue**: Acts as the message broker between the API Gateway and the Execution Workers, ensuring scalability and decoupling.
4. **Execution Worker**: A background service that orchestrates the execution of code tasks.
5. **C++ Sandbox Engine**: A highly secure, isolated environment (utilizing technologies like Linux namespaces, seccomp, and cgroups) to safely compile and run untrusted code.
6. **PostgreSQL DB**: The persistent storage layer maintaining state, execution logs, and analytics.
