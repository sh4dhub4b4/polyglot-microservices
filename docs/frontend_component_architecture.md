# Frontend Component Architecture

## 1. Overview
The Polyglot Microservices Platform frontend provides a rich, interactive, and responsive user interface for the Classroom Dashboard and code execution environments. It is built with **React** and **Vite**, prioritizing speed, modularity, and developer experience. 

A key differentiator of this architecture is the **hybrid execution model**: it combines **client-side WebAssembly (WASM)** for high-performance, secure local execution of languages like C/C++/Rust, with **server-side WebSocket-based execution** for languages like Python and Java. Both execution models are seamlessly abstracted behind a unified `xterm.js` terminal interface.

---

## 2. Technology Stack
* **Framework:** React 18+ (Functional Components, Hooks)
* **Build Tool:** Vite (Lightning-fast HMR, optimized production builds)
* **Language:** TypeScript (Type safety, superior IDE support, predictable refactoring)
* **Styling:** Tailwind CSS (Utility-first styling, rapid UI development)
* **State Management:** Zustand (Lightweight, unopinionated global state)
* **Code Editor:** Monaco Editor (VS Code's core editor, rich syntax highlighting, autocomplete)
* **Terminal:** xterm.js (Full-featured terminal emulation for interactive I/O)
* **WASM Integration:** Emscripten / Web Workers (Non-blocking client-side execution)

---

## 3. Directory Structure
The project follows a feature-based structure to ensure scalability as the platform grows.

```text
src/
 ┣ assets/              # Static assets (images, fonts, global CSS)
 ┣ components/          # Reusable UI components
 ┃ ┣ common/            # Buttons, Modals, Loaders, Layout components
 ┃ ┣ dashboard/         # Classroom Dashboard specific components (CourseCards, Activity)
 ┃ ┣ editor/            # Monaco Editor wrappers
 ┃ ┗ terminal/          # xterm.js integration component
 ┣ features/            # Feature-based modules
 ┃ ┣ auth/              # Authentication logic & components
 ┃ ┣ classroom/         # Classroom & Assignment logic
 ┃ ┗ workspace/         # IDE workspace management
 ┣ hooks/               # Custom React hooks (e.g., useWasm, useWebSocket)
 ┣ layouts/             # Page layouts (e.g., MainLayout, WorkspaceLayout)
 ┣ pages/               # Route components (Dashboard, IDE, Settings)
 ┣ services/            # External integrations
 ┃ ┣ api/               # REST API clients (Axios/Fetch wrappers)
 ┃ ┣ ws/                # WebSocket connection management
 ┃ ┗ wasm/              # Web Worker wrappers for WASM execution
 ┣ store/               # Zustand stores
 ┣ styles/              # Global styles, Tailwind configuration
 ┣ utils/               # Helper functions
 ┗ App.tsx              # Root component and Routing
```

---

## 4. Core Components Architecture

### 4.1. Classroom Dashboard (`pages/Dashboard`)
The landing area for students and instructors, providing an overview of courses, assignments, and analytics.
* **Component Breakdown:**
  * `<DashboardLayout>`: Main wrapper containing sidebar navigation and a top app bar.
  * `<CourseGrid>`: Displays a grid of `<CourseCard>` components for enrolled courses.
  * `<AssignmentTable>`: A sortable/filterable data table showing pending, completed, and upcoming assignments with status indicators.
  * `<ProgressTracker>`: Visual representations (charts/bars) of student progress.

### 4.2. Workspace / IDE (`pages/Workspace`)
The primary interface for writing, testing, and executing code.
* **Layout:** Resizable split panes managing the Sidebar, Editor, and Terminal.
* **Component Breakdown:**
  * `<FileExplorer>`: Tree view managing virtual (WASM filesystem) or remote files.
  * `<EditorContainer>`: A React wrapper around `@monaco-editor/react`. Handles language-specific syntax highlighting, themes, and captures the current code buffer for execution.
  * `<InteractiveTerminal>`: A React wrapper around `xterm.js`. Handles raw user input (stdin) and displays stdout/stderr using standard ANSI escape codes for coloring and formatting.

---

## 5. Interactive Execution & I/O Handling

The `<InteractiveTerminal>` is the bridge between the user and the execution engine. It uses `xterm-addon-fit` for responsive resizing and `xterm-addon-webgl` for rendering performance.

### 5.1. Hybrid Execution Strategy
When the user clicks "Run", the frontend determines the execution target based on the selected language:

#### A. Client-Side WASM (C / C++ / Rust)
To ensure the main React UI thread remains responsive (especially during infinite loops or heavy computation), WASM execution is offloaded.
1. **Web Workers:** The compiled WASM module is loaded and executed inside a dedicated Web Worker (`services/wasm/wasmWorker.ts`).
2. **I/O Redirection:**
   * **Stdout:** Standard output from the WASM runtime (e.g., `printf`) is captured and sent via `postMessage` to the main thread, which directly calls `xterm.write()`.
   * **Stdin:** When the WASM module blocks for input (e.g., `scanf`), it halts execution and requests input. Using `SharedArrayBuffer` and `Atomics.wait()`, the worker pauses synchronously while the main thread captures the user's input from `xterm.js` and writes it to the shared buffer, allowing the worker to resume.

#### B. Server-Side Execution (Python / Java / Go)
For languages executed securely in the backend Kubernetes sandboxes:
1. **WebSocket Connection:** The frontend establishes a persistent connection to the API Gateway (`ws://<host>/ws/execute`).
2. **Initialization:** The source code and execution parameters are sent as an initial JSON payload.
3. **I/O Streaming:**
   * **Stdout/Stderr:** The Gateway pushes real-time execution logs from the backend PTY (pseudo-terminal). The frontend routes these directly to `xterm.write()`.
   * **Stdin:** User keystrokes in `xterm.js` are captured via `xterm.onData` and sent immediately over the WebSocket as structured messages (`{ "type": "stdin", "data": "..." }`) to be injected into the remote process.

---

## 6. State Management

Using **Zustand** ensures a scalable, boilerplate-free approach to managing cross-component state.
* `useAuthStore`: Manages JWT tokens, user identity, and RBAC roles (Student/Instructor/Admin).
* `useWorkspaceStore`: Tracks the active file, selected programming language, editor theme, and layout pane sizes.
* `useTerminalStore`: Manages the execution context. Tracks whether the terminal is `Connected`, `Disconnected`, or `Executing`, buffers output history for pane resizing, and holds references to active WebSockets or Web Workers for lifecycle management (e.g., killing a runaway process).

---

## 7. Complete Interaction Flow

1. **Write Code:** The user selects a language (e.g., "Python") and writes code in `<EditorContainer>`.
2. **Trigger Execution:** The user clicks "Run".
3. **Routing:** The `<Workspace>` checks `useWorkspaceStore` for the active language.
4. **If Server-Side (Python):**
   * `ExecutionManager` connects to the API Gateway WebSocket.
   * `<InteractiveTerminal>` attaches its input listener to the WebSocket sender.
   * Code is transmitted, and execution begins in the K8s sandbox.
5. **If Client-Side (C++ WASM):**
   * `WasmManager` spawns or reuses a Web Worker.
   * The WASM binary is loaded into the worker.
   * `<InteractiveTerminal>` attaches its input listener to the Web Worker's stdin bridge.
   * Execution runs securely and instantly in the browser.
6. **Teardown:** Upon execution completion (or if the user clicks "Stop"), connections are closed, workers are terminated, and the `useTerminalStore` resets the state to `Idle`.
