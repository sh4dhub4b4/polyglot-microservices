# UI Wireframes & Layout Structure

This document outlines the structural layout of the Polyglot Microservices Platform frontend. It breaks down the spatial arrangement of the Core Dashboard and the Web IDE.

## 🖥️ 1. Core Dashboard Layout

The dashboard is the landing page where users manage their workspaces and select challenges.

```text
+-----------------------------------------------------------------------------+
|  [Logo] Polyglot Platform        [Dashboard] [Challenges]    [User Profile] |
+-----------------------------------------------------------------------------+
|                                                                             |
|  Welcome back, Developer!                                                   |
|                                                                             |
|  +---------------------------+  +----------------------------------------+  |
|  |  Quick Start              |  |  Active Workspaces                     |  |
|  |                           |  |                                        |  |
|  |  [ ] Python 3.11          |  |  1. Data Structures (C++)   [Resume]   |  |
|  |  [ ] C++ 17               |  |  2. ML Pipeline (Python)    [Resume]   |  |
|  |  [ ] Go 1.21              |  |                                        |  |
|  |                           |  |                                        |  |
|  |  [ Create Workspace ]     |  |  [ View All Workspaces ]               |  |
|  +---------------------------+  +----------------------------------------+  |
|                                                                             |
+-----------------------------------------------------------------------------+
```

## 💻 2. Web IDE & Execution Interface

This is the primary workspace where coding and execution happen. It adopts a modern, VS Code-like three-pane layout.

```text
+-----------------------------------------------------------------------------+
| [<- Back]  Workspace: Data Structures                 [Save]  [Run Code >]  |
+-----------------------------------------------------------------------------+
|               |                                                             |
|  Files        |   main.cpp  x                                               |
|  [-] src      |-------------------------------------------------------------|
|    - main.cpp |  1 | #include <iostream>                                    |
|    - utils.h  |  2 |                                                        |
|               |  3 | int main() {                                           |
|  [-] data     |  4 |     std::cout << "Hello Polyglot!" << std::endl;       |
|    - input.txt|  5 |     return 0;                                          |
|               |  6 | }                                                      |
|               |  7 |                                                        |
|               |  8 |                                                        |
|               |  9 |                                                        |
|               | 10 |                                                        |
|---------------+-------------------------------------------------------------|
|  Standard In  |   Terminal Output (xterm.js)                                |
|---------------|-------------------------------------------------------------|
|               |   $ Provisioning C++ Sandbox... Done.                       |
|               |   $ Compiling main.cpp... Done.                             |
|               |   $ Executing...                                            |
| [Provide      |                                                             |
|  input here]  |   Hello Polyglot!                                           |
|               |                                                             |
|               |   [Process exited with code 0 in 0.42s]                     |
|               |                                                             |
+-----------------------------------------------------------------------------+
```

### Layout Components

1.  **Top Navigation Bar:**
    *   Breadcrumbs and back button.
    *   Workspace Title.
    *   Action Buttons: `Save`, `Run Code`. The `Run Code` button is the primary Call To Action (CTA).

2.  **Left Sidebar (File Explorer / Inputs):**
    *   **Upper half:** File tree for multi-file support (if applicable).
    *   **Lower half:** A simple text area for defining Standard Input (`STDIN`) to be piped into the executing program.

3.  **Main Content Area (Code Editor):**
    *   Monaco Editor (or similar) providing syntax highlighting, line numbers, and basic auto-completion.
    *   Tabbed interface for editing multiple files.

4.  **Bottom Pane (Interactive Terminal):**
    *   Powered by `xterm.js`.
    *   Receives real-time chunks via WebSocket.
    *   Displays system messages (e.g., "Provisioning..."), standard output (`STDOUT`), standard error (`STDERR`), and final execution metrics (exit code, duration).
