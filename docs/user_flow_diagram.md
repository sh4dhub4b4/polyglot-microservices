# User Flow Diagram

This document maps out the logical flowchart of user interactions and system responses within the Polyglot Microservices Platform frontend.

## 🔀 Frontend Interaction Flow

```mermaid
flowchart TD
    A[User Lands on Dashboard] --> B{Is Authenticated?}
    B -- No --> C[Login / Sign Up Page]
    C --> A
    B -- Yes --> D[Select Workspace / Language]
    
    D --> E[Open Main IDE View]
    E --> F[Code Editor Pane]
    E --> G[Standard Input Pane]
    E --> H[Interactive Terminal / Output Pane]
    
    F --> I[Type/Edit Code]
    I --> J{Ready to Run?}
    J -- No --> I
    
    G --> K[Enter Custom STDIN (Optional)]
    K --> J
    
    J -- Yes --> L((Click "Run"))
    L --> M[Frontend Opens WebSocket Connection]
    
    M --> N[Display "Provisioning Sandbox..." in Terminal]
    N --> O{Execution Status Updates}
    
    O -- "Code Running" --> P[Stream STDOUT/STDERR to Terminal]
    P --> Q[Execution Completes]
    Q --> R[Display Exit Code and Execution Time]
    
    O -- "Error" --> S[Display Error Message (e.g., Timeout, OOM)]
    S --> T[Suggest Fixes / Highlight Lines]
    
    R --> U{Analyze Results}
    U -- Needs Fix --> I
    U -- Success --> V[Submit / Save Workspace]
```

### Detailed Flow Descriptions
- **Dashboard Selection:** Users choose their preferred programming language (Python, C++, Java, etc.), which dictates the syntax highlighting and execution engine parameters.
- **WebSocket Connection:** When the user clicks "Run", the UI prevents multiple submissions and establishes a WebSocket connection to `ws://<api-gateway>/ws/execute`.
- **Streaming Output:** The frontend leverages `xterm.js` to parse incoming ANSI escape codes and raw text over the WebSocket, rendering it incrementally so the user doesn't have to wait for the entire process to finish before seeing output.
