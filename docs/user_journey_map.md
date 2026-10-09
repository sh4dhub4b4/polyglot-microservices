# User Journey Map

This document tracks the emotional state and functional steps of a user (a student, candidate, or developer) interacting with the Polyglot Microservices Platform.

## 🗺️ User Journey Timeline

```mermaid
journey
    title Polyglot Platform: Developer Journey
    section Discovery & Onboarding
      Access Platform Dashboard: 5: User
      View available challenges/workspaces: 4: User
      Select target programming language: 4: User
    section Writing Code
      Open Web IDE (Frontend): 5: User
      Read instructions/problem statement: 4: User
      Write code with syntax highlighting: 5: User
      Input custom STDIN: 3: User
    section Execution & Feedback
      Click "Run Code": 4: User
      Platform provisions sandbox: 3: System
      Streaming execution updates via WebSocket: 5: System
      View STDOUT, STDERR, and execution time: 4: User
    section Iteration
      Analyze errors/output: 3: User
      Modify code and re-run: 4: User
      Complete challenge successfully: 5: User
```

### Emotion Scale
* **5 - Delighted**: Smooth experience (e.g., instant feedback, fast load times).
* **4 - Satisfied**: Expected behavior, clear instructions.
* **3 - Neutral/Waiting**: Brief waiting periods (sandbox provisioning, reading).
* **1-2 - Frustrated**: Only occurs if system errors or timeouts happen.

### Key Touchpoints
- **Web IDE (Frontend)**: The central hub for the user. Must feel responsive and familiar (like VS Code).
- **Interactive Terminal**: Crucial for real-time feedback. Powered by xterm.js to give a native terminal feel.
- **Run Button**: The most critical interaction. The delay between clicking "Run" and seeing the first output must be minimized (handled by pre-warmed K8s pods).
