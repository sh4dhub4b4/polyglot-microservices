# Ace 2.0 (Polyglot Microservices Platform) — Frontend Developer Guide

This guide documents the frontend directory structure, architectural conventions, role hierarchy, and extension procedures for the **Academic-First Glass-Bento UI/UX** ecosystem in Ace 2.0.

---

## 1. Directory Structure & Role-Based Hierarchy

Components and pages in `src/frontend-web/` are segregated into structured role domains to enable seamless feature expansion and predictable debugging:

```
src/frontend-web/src/
├── components/
│   ├── common/                  # Universal UI Building Blocks
│   │   ├── GoogleIcon.tsx       # Standalone Vector SVG Icon System
│   │   └── GoogleNavBar.tsx     # Google Classroom Top Nav + 9-Dot Waffle Menu
│   ├── CodeEditor.tsx           # Monaco Editor Core & Telemetry
│   ├── Terminal.tsx             # xterm.js WebShell Terminal
│   ├── FileExplorer.tsx         # Multi-file Tree & Tab Management
│   └── ProtectedRoute.tsx       # Auth Route Guard
├── pages/
│   ├── admin/                   # Role Domain: University Administrators
│   │   ├── index.ts             # Barrel Export
│   │   ├── AdminDashboard.tsx   # Quota, audit logs, tenant management
│   │   ├── SemesterManage.tsx   # Semester lifecycle management
│   │   └── CatalogPage.tsx      # Master Course Catalog
│   ├── faculty/                 # Role Domain: Instructors & TAs
│   │   ├── index.ts             # Barrel Export
│   │   ├── TeacherCoursePage.tsx# 4-Tab Classroom Workflow (Stream/Classwork/People/Grades)
│   │   ├── GradebookPage.tsx    # Matrix Gradebook with Manual Overrides
│   │   ├── CourseModulesPage.tsx# Hierarchical Modules (Units -> Modules -> Topics)
│   │   ├── FacultyProgressPage.tsx # Student cohort analytics
│   │   └── ExamCreatePage.tsx   # Proctored Exam Authoring
│   ├── student/                 # Role Domain: Undergraduate & Graduate Students
│   │   ├── index.ts             # Barrel Export
│   │   ├── StudentCourses.tsx   # Enrolled Course Browser & Enrollment
│   │   ├── StudentGradesPage.tsx# Personal Course Grade Records
│   │   ├── StudentProgressPage.tsx # Topic completion checklist
│   │   ├── ExamTakePage.tsx     # Fullscreen Proctored Exam Flow (Strike Tracker)
│   │   └── ExamResultsPage.tsx  # Exam feedback and score breakdown
│   ├── Dashboard.tsx            # Universal Glass-Bento Classroom Hub (Pillar 1)
│   ├── Workspace.tsx            # Dev Code-Workspace (Pillar 2 - VS Code Engine)
│   ├── ArenaPage.tsx            # CTF, Scoreboard & Keynotes (Pillar 3)
│   └── Login.tsx                # Multi-tenant Sign-in Screen
├── services/
│   ├── api.ts                   # Gateway REST Client (Offline fallback enabled)
│   └── executionService.ts      # WebSocket & In-Browser Pyodide WASM Engine
└── store/
    ├── authStore.ts             # JWT Auth & Multi-Role State
    ├── courseStore.ts           # Academic Course offerings & autograder state
    ├── catalogStore.ts          # University catalog & semester state
    └── workspaceStore.ts        # Tabs, active file, code, and execution state
```

---

## 2. The 3 Core Pillars & Visual Aesthetics

Ace 2.0 is designed with a **Hybrid Glass-Bento + Google Classroom Academic Architecture**:

1. **Pillar 1: Academic Classroom Hub (`Dashboard.tsx`, `TeacherCoursePage.tsx`)**
   - **Top Navigation**: Universal `GoogleNavBar` with 9-dot Waffle menu.
   - **Bento Grid**: Modular density displaying Hero Course, Compute Quotas, Quick WASM Scratchpad, CTF Pod status, and Proctored Exam notifications.
   - **4-Tab Course Lifecycle**:
     - `Stream`: Announcements feed, course header illustration, upcoming work box, invite codes.
     - `Classwork`: Hierarchical topics, auto-graded coding assignments, starter resources.
     - `People`: Teacher list, enrolled student roster, and invite actions.
     - `Grades`: Class performance matrix with links to the full Gradebook.

2. **Pillar 2: Dev Code-Workspace (`Workspace.tsx`)**
   - Universal navigation with classroom breadcrumbs (`Classes / Course / Active File`).
   - Assignment header context showing due dates and direct autograder **"Turn In"** button.
   - 48px Activity bar, collapsible file tree, multi-tab Monaco editor, draggable xterm.js terminal splitter handle, and execution environment selector (`Browser WASM` vs `Isolated K8s Sandbox`).

3. **Pillar 3: Arena, Seminars & CTF (`ArenaPage.tsx`)**
   - Dynamic CTF challenge catalog with isolated sandbox target pod launch status (`ctf-target-...`).
   - Real-time interactive WebShell (`ctf@pod:~$`) connected to vulnerable targets.
   - Live Scoreboard with real-time rank shift animations.
   - Synchronized Keynote & Seminar split-screen presenter.

---

## 3. Adding New Role-Specific Features

When adding new pages or features:

1. **Classify the Role**:
   - If university-wide/tenant administration: add to `src/pages/admin/` and export in `src/pages/admin/index.ts`.
   - If teacher/grading/instructor: add to `src/pages/faculty/` and export in `src/pages/faculty/index.ts`.
   - If student-facing: add to `src/pages/student/` and export in `src/pages/student/index.ts`.
2. **Mount Route in `src/App.tsx`**:
   - Import the component from `./pages/<role>` and register inside `<Routes>` protected by `<ProtectedRoute>`.
3. **Use Common Navigation & Icons**:
   - Always mount `<GoogleNavBar />` at the top of pages or inherit its breadcrumb system.
   - Use `<GoogleIcon name="..." />` from `src/components/common/GoogleIcon.tsx` for consistent, lightweight vector SVGs without external icon dependencies.
4. **Build Verification**:
   - Always run `npm run build` inside `src/frontend-web` to verify zero TypeScript errors and clean bundle compilation.
