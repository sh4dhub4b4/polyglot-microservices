# Tenant App: The Student End

**Target:** The End-User (University Students).

## Core Experience
The student experience is unified into a single, high-performance web application designed to mimic the categorization and speed of Categorized Workspace. There is no infrastructure to set up, no local dependencies to install.

## Key Features & UX
- **Zero-Reload SPA:** Built on Next.js/React. Switching contexts is instantaneous.
- **Categorized Workspace Categorization:**
  - `📚 CLASS WORK`: Read-only templates pushed by the Faculty.
  - `💻 PERSONAL WORKSPACE`: Fully isolated environments where the student has complete control. By default, these execute via client-side WASM.
  - `🏆 EVENTS`: High-stakes, network-isolated environments for exams and CTFs.
- **Real-Time Interactive Terminal:** WebSockets stream standard input/output (`cin`/`cout`) seamlessly to the backend Kubernetes pod.
- **Session State Preservation:** A student can start a heavy compilation in `#lab-1`, switch to `#my-project` to write a Python script, and switch back without losing the terminal stream.
