# Explorer M1-1 Handoff Report: SQLite Mock Seed Data Specification

**Author**: Explorer M1-1 (SQLite Mock Seed Data Specialist)  
**Date**: 2026-10-11  
**Target Milestone**: Milestone 1 (Local Emulation, Seed Data & Gateway Contracts)  
**Target File**: `src/api-gateway/src/infrastructure/local_supabase_client.py`  

---

## 1. Observation

### 1.1 Existing Database Client Schema & Empty Tables
Direct inspection of `src/api-gateway/src/infrastructure/local_supabase_client.py` and the active SQLite database `src/api-gateway/platform_local.db` revealed:
- `local_supabase_client.py` lines 207–213 define the initialized table set:
  ```python
  tables = [
      "pod_catalog", "tenants", "users", "course_catalog", "semesters",
      "course_offerings", "enrollments", "assignments", "announcements",
      "submissions", "billing_transactions", "exams", "exam_questions",
      "exam_sessions", "exam_submissions", "course_modules", "course_resources",
      "tenant_enabled_pods"
  ]
  ```
- **Missing Tables**: `ctf_challenges` and `scoreboard` are **missing** from the initialized `tables` array in `local_supabase_client.py`.
- **Empty Tables in Active Database**: Querying `platform_local.db` confirmed zero rows for key requirement entities:
  - `course_modules`: **0 rows**
  - `course_resources`: **0 rows**
  - `exams`: **0 rows**
  - `exam_questions`: **0 rows**
  - `submissions`: **0 rows**
  - `assignments`: **2 rows** (only for CSE 4101, none for CSE 3205)
- **One-Time Seed Trap**: `local_supabase_client.py` line 219–221 contains:
  ```python
  cursor.execute("SELECT COUNT(*) FROM tenants")
  if cursor.fetchone()[0] == 0:
      self._seed_default_data()
  ```
  Because `tenants` already contains 1 row (`12345678-1234-5678-1234-567812345678`), simply restarting the backend will never invoke `_seed_default_data()` unless per-table checks or a reset/migration hook are introduced.

### 1.2 Academic Router Endpoints & Schemas
- **Course Modules**: `academic_router.py` lines 795–804 and 837 expect:
  ```python
  {
      "id": str,
      "course_offering_id": str,
      "parent_id": Optional[str],
      "title": str,
      "description": str,
      "content_type": str,   # "unit" | "module" | "lesson" | "assignment" | "quiz" | "resource"
      "sort_order": int,
      "content": str         # serialized JSON string
  }
  ```
  `CourseModulesPage.tsx` lines 94–97 recursively renders:
  ```typescript
  const childrenOf = (parentId: string) => sorted.filter(m => m.parent_id === parentId);
  const roots = sorted.filter(m => !m.parent_id);
  ```
  Therefore:
  - Root items (`parent_id: None`) represent **Units** (Depth 0).
  - First-level children (`parent_id: <unit_id>`) represent **Modules** (Depth 1).
  - Second-level children (`parent_id: <module_id>`) represent **Topics** (Depth 2: lessons, assignments, quizzes, resources).

- **Course Resources**: `academic_router.py` lines 1051–1058 and 1066–1074 expect:
  ```python
  {
      "id": str,
      "course_offering_id": str,
      "uploaded_by": str,
      "title": str,
      "file_type": str,       # "pdf" | "github" | "document" | "link"
      "file_url": str,
      "file_size_bytes": Optional[int],
      "created_at": str
  }
  ```

- **Exams & Questions**: `exam_router.py` lines 75–87 and 175–185 expect:
  - `exams`:
    - `id`, `course_offering_id`, `faculty_id`, `tenant_id`, `title`, `description`, `start_time`, `end_time`, `max_attempts`, `configuration` (JSON string), `status` ("published" | "active" | "draft").
    - Note: `student_list_exams` checks `in_("status", ["published", "scheduled", "active"])`. Thus, seeded exams must have `status: "published"` to be visible to students.
  - `exam_questions`:
    - `id`, `exam_id`, `title`, `description`, `language` ("python" | "cpp-basic"), `max_marks` (float), `hidden_test_cases` (JSON string array), `starter_code`, `sort_order`.

- **Submissions**: `academic_router.py` lines 287–299 and `PROJECT.md` Contract 1 require:
  - `id`, `assignment_id`, `student_id`, `source_code`, `language`, `status` ("graded"), `submitted_at`, `stdout`, `stderr`, `tests_passed`, `tests_total`, `marks_awarded`, `grader_feedback`, `execution_time_ms`, `memory_usage_kb`, `exit_code`.

- **CTF Challenges & Scoreboard**: `ArenaPage.tsx` lines 5–26, 28–79, and `PROJECT.md` Contract 3 specify:
  - `ctf_challenges`:
    - `id`, `title`, `category` (`ALGO`, `PWN`, `CRYPTO`, `REVERSE`, `WEB`), `points`, `solved_count` (and `solvedCount`), `difficulty` ("Easy" | "Medium" | "Hard" | "Extreme"), `description`, `flag` (`ACE{...}`), `is_target_active` (and `isTargetActive`), `port`, `target_pod_id` (and `targetPodId`), `is_solved` (and `isSolved`).
  - `scoreboard`:
    - `id`, `rank`, `team` (and `team_name`), `university`, `solved` (and `solved_count`), `points`, `points_delta`, `solved_categories`, `rank_shift`, `trend` ("same" | "up" | "down"), `last_submission` (and `lastSubmission`).

---

## 2. Logic Chain

1. **Deterministic Primary & Foreign Keys**:
   - In `local_supabase_client.py`:
     - Tenant ID: `12345678-1234-5678-1234-567812345678`
     - Faculty ID: `22222222-2222-2222-2222-222222222222` (Prof. Dr. Rahman)
     - Student ID: `33333333-3333-3333-3333-333333333333` (Karim Ahmed)
     - CSE 4101 Offering ID: `aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa`
     - CSE 3205 Offering ID: `bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb`
   - Using fixed, deterministic UUIDs for all seeded modules, resources, exams, assignments, and submissions ensures strict relational integrity. Any test or frontend component fetching by ID receives consistent data across process restarts.

2. **Hierarchical Modeling for Course Modules (Units -> Modules -> Topics)**:
   - Level 0 (Unit): `parent_id = None`, `content_type = "unit"`
   - Level 1 (Module): `parent_id = <unit_id>`, `content_type = "module"`
   - Level 2 (Topic): `parent_id = <module_id>`, `content_type = "lesson"` or `"assignment"` or `"quiz"` or `"resource"`
   - This exact shape renders automatically in `CourseModulesPage.tsx` because the component filters `roots = sorted.filter(m => !m.parent_id)` and recurses on `childrenOf(m.id)`.

3. **Multiple-Choice and Coding Question Architecture in Exam Engine**:
   - `ExamTakePage.tsx` renders Monaco Editor and submits `source_code` to `/student/exams/{exam_id}/submit`.
   - For Multiple-Choice Questions (MCQ): We format the options (`A`, `B`, `C`, `D`) in `description`, provide starter code printing or returning the choice (e.g. `answer = "B"\nprint(answer)`), and set `hidden_test_cases` to expect the exact letter output. This enables automated grading through the standard Python grader without modifying frontend code.
   - For Coding Questions: We provide realistic algorithmic problems (e.g., Raft state transition validator, LRU page fault simulator) with starter boilerplate and multiple weighted hidden test cases.

4. **Realistic Execution Metrics for Auto-Grader**:
   - The original requirements dictate `execution_time_ms` in the range 120ms–450ms, `memory_usage_kb` in the range 1024KB–8192KB, and `exit_code: 0`.
   - Seeding submissions with concrete execution metrics (`142.5ms` / `2560.0KB`, `210.0ms` / `4096.0KB`, `320.4ms` / `1850.0KB`) ensures that `GradebookPage.tsx` lines 179–184 and teacher submission modals immediately display real RAM and runtime badges.

5. **Dual-Contract Compatibility for Arena (Scoreboard & CTF Challenges)**:
   - The frontend `ArenaPage.tsx` defines TypeScript interfaces using camelCase (`solvedCount`, `isTargetActive`, `targetPodId`, `isSolved`, `lastSubmission`), whereas PostgREST and backend conventions use snake_case (`solved_count`, `is_target_active`, etc.).
   - By supplying **both** key variants in the seeded dictionaries, the data is 100% interoperable whether rendered via `ArenaPage.tsx` state or consumed via the `/api/v1/arena/*` REST endpoints.

---

## 3. Caveats

1. **`LocalTableQuery.order` String Sorting Limitation**:
   - In `local_supabase_client.py` line 179:
     ```python
     filtered.sort(key=lambda x: str(x.get(col) or ""), reverse=desc)
     ```
   - Numeric columns like `sort_order` or `rank` are stringified before sorting. To prevent lexicographical misordering (e.g. `"10"` sorting before `"2"`), seeded `sort_order` values should use single-digit sequences (`1, 2, 3...`) or 2-digit zero-padded numbers (`01, 02...`), and `rank` should be 1..9. The implementer should also consider adjusting the sort lambda to try `float(x.get(col))` when possible.
2. **Gradebook API Projection**:
   - In `academic_router.py` lines 513–520, the `/teacher/courses/{id}/gradebook` endpoint currently projects only `assignment_id`, `assignment_title`, `marks_awarded`, `max_marks`, `status`, and `submitted_at`. To display the execution metrics in the gradebook expansion view, the implementer must ensure `execution_time_ms`, `memory_usage_kb`, and `exit_code` are included in that projection dictionary.
3. **Database Re-Seed Mechanism**:
   - Simply adding dictionary entries to `_seed_default_data()` in `local_supabase_client.py` will not affect an already existing `platform_local.db` unless `platform_local.db` is deleted or the initialization logic checks each table individually. The seed implementation should check if `course_modules` is empty (`COUNT == 0`) and run the new seed routines.

---

## 4. Conclusion & Concrete Seed Definitions

The following Python dictionaries and initialization code are ready to be integrated directly into `src/api-gateway/src/infrastructure/local_supabase_client.py`.

### 4.1 Update `tables` Array in `_init_db()`
Add `"ctf_challenges"` and `"scoreboard"` to the initialized table list:
```python
tables = [
    "pod_catalog", "tenants", "users", "course_catalog", "semesters",
    "course_offerings", "enrollments", "assignments", "announcements",
    "submissions", "billing_transactions", "exams", "exam_questions",
    "exam_sessions", "exam_submissions", "course_modules", "course_resources",
    "tenant_enabled_pods", "ctf_challenges", "scoreboard"
]
```

---

### 4.2 Seed Specification 1: `course_modules` (Hierarchy for CSE 4101 & CSE 3205)

```python
# Course Offering IDs
offering_1 = "aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa"  # CSE 4101
offering_2 = "bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb"  # CSE 3205

course_modules_seed = [
    # ═════════════════════════════════════════════════════════════════════════
    # CSE 4101: Distributed Systems & Microservices
    # ═════════════════════════════════════════════════════════════════════════
    # UNIT 1
    {
        "id": "41010000-0001-0000-0000-000000000000",
        "course_offering_id": offering_1,
        "parent_id": None,
        "title": "Unit 1: Foundations of Distributed Systems & RPCs",
        "description": "Models of distributed computation, networking fallacies, and high-performance serialization.",
        "content_type": "unit",
        "sort_order": 1,
        "content": json.dumps({"credits_weight": 0.3, "estimated_hours": 12}),
    },
    # Module 1.1 under Unit 1
    {
        "id": "41010000-0001-0100-0000-000000000000",
        "course_offering_id": offering_1,
        "parent_id": "41010000-0001-0000-0000-000000000000",
        "title": "Module 1.1: Logical Clocks & Causal Ordering",
        "description": "Lamport timestamps, vector clocks, happened-before relations, and matrix clocks.",
        "content_type": "module",
        "sort_order": 1,
        "content": json.dumps({"prerequisites": ["Networking Basics"]}),
    },
    # Topics under Module 1.1
    {
        "id": "41010000-0001-0101-0000-000000000000",
        "course_offering_id": offering_1,
        "parent_id": "41010000-0001-0100-0000-000000000000",
        "title": "Topic 1.1.1: Lamport Timestamps & Total Order",
        "description": "Mathematical formulation of partial vs total ordering across asynchronous nodes.",
        "content_type": "lesson",
        "sort_order": 1,
        "content": json.dumps({"reading_mins": 25, "slides_ref": "lec01_distributed_arch.pdf"}),
    },
    {
        "id": "41010000-0001-0102-0000-000000000000",
        "course_offering_id": offering_1,
        "parent_id": "41010000-0001-0100-0000-000000000000",
        "title": "Topic 1.1.2: Vector Clocks in C++ Lab",
        "description": "Implement causally ordered message broadcast using vector clock arrays.",
        "content_type": "assignment",
        "sort_order": 2,
        "content": json.dumps({"starter_repo": "https://github.com/polyglot-edu/cse4101-grpc-benchmarks"}),
    },
    {
        "id": "41010000-0001-0103-0000-000000000000",
        "course_offering_id": offering_1,
        "parent_id": "41010000-0001-0100-0000-000000000000",
        "title": "Topic 1.1.3: Causal Concurrency Diagnostic Quiz",
        "description": "Formative evaluation on vector timestamp dominance and concurrent event detection.",
        "content_type": "quiz",
        "sort_order": 3,
        "content": json.dumps({"questions_count": 5, "time_limit_mins": 15}),
    },

    # Module 1.2 under Unit 1
    {
        "id": "41010000-0001-0200-0000-000000000000",
        "course_offering_id": offering_1,
        "parent_id": "41010000-0001-0000-0000-000000000000",
        "title": "Module 1.2: Remote Procedure Calls & Protocol Buffers",
        "description": "Zero-copy framing, gRPC HTTP/2 streams, and Protobuf schema evolution.",
        "content_type": "module",
        "sort_order": 2,
        "content": json.dumps({"tools": ["protoc", "grpc-tools"]}),
    },
    {
        "id": "41010000-0001-0201-0000-000000000000",
        "course_offering_id": offering_1,
        "parent_id": "41010000-0001-0200-0000-000000000000",
        "title": "Topic 1.2.1: High-Throughput gRPC Streaming in Go",
        "description": "Bi-directional streaming RPCs with channel-based backpressure in Go 1.22.",
        "content_type": "lesson",
        "sort_order": 1,
        "content": json.dumps({"reading_mins": 35}),
    },

    # UNIT 2
    {
        "id": "41010000-0002-0000-0000-000000000000",
        "course_offering_id": offering_1,
        "parent_id": None,
        "title": "Unit 2: Consensus & Fault Tolerance",
        "description": "State machine replication, quorum systems, Raft leader election, and split-brain resolution.",
        "content_type": "unit",
        "sort_order": 2,
        "content": json.dumps({"credits_weight": 0.4, "estimated_hours": 16}),
    },
    # Module 2.1 under Unit 2
    {
        "id": "41010000-0002-0100-0000-000000000000",
        "course_offering_id": offering_1,
        "parent_id": "41010000-0002-0000-0000-000000000000",
        "title": "Module 2.1: The Raft Consensus Algorithm",
        "description": "Decomposed consensus: leader election, log replication, safety invariants, and joint consensus.",
        "content_type": "module",
        "sort_order": 1,
        "content": json.dumps({"paper": "Ongaro & Ousterhout ATC 2014"}),
    },
    {
        "id": "41010000-0002-0101-0000-000000000000",
        "course_offering_id": offering_1,
        "parent_id": "41010000-0002-0100-0000-000000000000",
        "title": "Topic 2.1.1: Leader Election & Heartbeat Safety",
        "description": "Randomized election timeouts, split-vote mitigation, and candidate term promotions.",
        "content_type": "lesson",
        "sort_order": 1,
        "content": json.dumps({"reading_mins": 40}),
    },
    {
        "id": "41010000-0002-0102-0000-000000000000",
        "course_offering_id": offering_1,
        "parent_id": "41010000-0002-0100-0000-000000000000",
        "title": "Topic 2.1.2: Lab 04: Raft Consensus in C++",
        "description": "Full leader election and AppendEntries RPC implementation in modern C++.",
        "content_type": "assignment",
        "sort_order": 2,
        "content": json.dumps({"assignment_ref": "Lab 04: Raft Consensus in C++"}),
    },

    # UNIT 3
    {
        "id": "41010000-0003-0000-0000-000000000000",
        "course_offering_id": offering_1,
        "parent_id": None,
        "title": "Unit 3: Cloud-Native Microservices & Zero-Trust",
        "description": "Service mesh architecture, Envoy sidecars, mutual TLS (mTLS), and Kubernetes orchestrations.",
        "content_type": "unit",
        "sort_order": 3,
        "content": json.dumps({"credits_weight": 0.3, "estimated_hours": 10}),
    },
    {
        "id": "41010000-0003-0100-0000-000000000000",
        "course_offering_id": offering_1,
        "parent_id": "41010000-0003-0000-0000-000000000000",
        "title": "Module 3.1: Zero-Trust Networking & Service Mesh",
        "description": "SPIFFE/SPIRE identity attestation, mTLS certificate rotation, and rate-limiting proxies.",
        "content_type": "module",
        "sort_order": 1,
        "content": json.dumps({"tools": ["Envoy", "Istio"]}),
    },
    {
        "id": "41010000-0003-0101-0000-000000000000",
        "course_offering_id": offering_1,
        "parent_id": "41010000-0003-0100-0000-000000000000",
        "title": "Topic 3.1.1: Envoy Sidecar Traffic Interception",
        "description": "Configuring iptables REDIRECT rules and Envoy dynamic clusters via xDS API.",
        "content_type": "lesson",
        "sort_order": 1,
        "content": json.dumps({"reading_mins": 30}),
    },

    # ═════════════════════════════════════════════════════════════════════════
    # CSE 3205: Operating Systems & Kernels
    # ═════════════════════════════════════════════════════════════════════════
    # UNIT 1
    {
        "id": "32050000-0001-0000-0000-000000000000",
        "course_offering_id": offering_2,
        "parent_id": None,
        "title": "Unit 1: Kernel Architecture & Process Management",
        "description": "Privilege levels, traps, hardware interrupts, process table scheduling, and context switching.",
        "content_type": "unit",
        "sort_order": 1,
        "content": json.dumps({"credits_weight": 0.35, "estimated_hours": 14}),
    },
    # Module 1.1 under Unit 1
    {
        "id": "32050000-0001-0100-0000-000000000000",
        "course_offering_id": offering_2,
        "parent_id": "32050000-0001-0000-0000-000000000000",
        "title": "Module 1.1: System Calls & Trap Handling",
        "description": "x86-64 SYSCALL instruction, kernel stack pivoting, and register preservation in xv6.",
        "content_type": "module",
        "sort_order": 1,
        "content": json.dumps({"kernel": "xv6-riscv"}),
    },
    {
        "id": "32050000-0001-0101-0000-000000000000",
        "course_offering_id": offering_2,
        "parent_id": "32050000-0001-0100-0000-000000000000",
        "title": "Topic 1.1.1: User vs Kernel Mode Transition",
        "description": "Hardware protection rings, IDT dispatch, and sys_call vector table routing.",
        "content_type": "lesson",
        "sort_order": 1,
        "content": json.dumps({"reading_mins": 30, "slides_ref": "lec01_kernel_syscalls.pdf"}),
    },
    {
        "id": "32050000-0001-0102-0000-000000000000",
        "course_offering_id": offering_2,
        "parent_id": "32050000-0001-0100-0000-000000000000",
        "title": "Topic 1.1.2: Lab 01: Implementing Custom POSIX Syscall",
        "description": "Add a getproccnt() and trace() syscall into the kernel and test from user space.",
        "content_type": "assignment",
        "sort_order": 2,
        "content": json.dumps({"starter_repo": "https://github.com/polyglot-edu/cse3205-xv6-workspace"}),
    },

    # UNIT 2
    {
        "id": "32050000-0002-0000-0000-000000000000",
        "course_offering_id": offering_2,
        "parent_id": None,
        "title": "Unit 2: Virtual Memory & Page Tables",
        "description": "Paging architectures, multi-level page tables, TLB management, and page fault handling.",
        "content_type": "unit",
        "sort_order": 2,
        "content": json.dumps({"credits_weight": 0.35, "estimated_hours": 15}),
    },
    {
        "id": "32050000-0002-0100-0000-000000000000",
        "course_offering_id": offering_2,
        "parent_id": "32050000-0002-0000-0000-000000000000",
        "title": "Module 2.1: Page Table Traversal & MMU",
        "description": "CR3 register loading, 4-level x86 page tables, huge pages, and TLB shootdown interrupts.",
        "content_type": "module",
        "sort_order": 1,
        "content": json.dumps({"arch": "x86-64"}),
    },
    {
        "id": "32050000-0002-0101-0000-000000000000",
        "course_offering_id": offering_2,
        "parent_id": "32050000-0002-0100-0000-000000000000",
        "title": "Topic 2.1.1: Lab 02: Two-Level Page Table Walk in C",
        "description": "Simulate hardware MMU translation and bitwise page offset masking in C.",
        "content_type": "assignment",
        "sort_order": 1,
        "content": json.dumps({"starter_code": "pagemap.c"}),
    },

    # UNIT 3
    {
        "id": "32050000-0003-0000-0000-000000000000",
        "course_offering_id": offering_2,
        "parent_id": None,
        "title": "Unit 3: Concurrency, Futexes & File Systems",
        "description": "Kernel synchronization, spinlocks, reader-writer semaphores, inodes, and crash recovery.",
        "content_type": "unit",
        "sort_order": 3,
        "content": json.dumps({"credits_weight": 0.3, "estimated_hours": 12}),
    },
    {
        "id": "32050000-0003-0100-0000-000000000000",
        "course_offering_id": offering_2,
        "parent_id": "32050000-0003-0000-0000-000000000000",
        "title": "Module 3.1: Kernel Lockless Concurrency",
        "description": "Memory barriers, compare-and-swap (CAS), RCU (Read-Copy-Update), and ticket spinlocks.",
        "content_type": "module",
        "sort_order": 1,
        "content": json.dumps({"reading_mins": 45}),
    },
    {
        "id": "32050000-0003-0101-0000-000000000000",
        "course_offering_id": offering_2,
        "parent_id": "32050000-0003-0100-0000-000000000000",
        "title": "Topic 3.1.1: Lock-Free Ring Buffer Lab",
        "description": "Build an atomic single-producer single-consumer ring buffer in C11.",
        "content_type": "assignment",
        "sort_order": 1,
        "content": json.dumps({"starter_code": "ring_buffer.c"}),
    }
]
```

---

### 4.3 Seed Specification 2: `course_resources` (Lecture PDFs, GitHub Starters, Syllabi)

```python
faculty_id = "22222222-2222-2222-2222-222222222222"

course_resources_seed = [
    # ─── CSE 4101 Resources ───
    {
        "id": "res-4101-01",
        "course_offering_id": offering_1,
        "uploaded_by": faculty_id,
        "title": "CSE 4101 Official Syllabus & Course Policy (Fall 2026)",
        "file_type": "pdf",
        "file_url": "https://polyglot.edu/courses/cse4101/syllabus_fall2026.pdf",
        "file_size_bytes": 485200,
        "created_at": "2026-08-20T10:00:00Z"
    },
    {
        "id": "res-4101-02",
        "course_offering_id": offering_1,
        "uploaded_by": faculty_id,
        "title": "Lecture 01-04: Distributed Systems Architecture & RPC Protocol Slides",
        "file_type": "pdf",
        "file_url": "https://polyglot.edu/courses/cse4101/slides/lec01_distributed_arch.pdf",
        "file_size_bytes": 3840120,
        "created_at": "2026-08-25T14:30:00Z"
    },
    {
        "id": "res-4101-03",
        "course_offering_id": offering_1,
        "uploaded_by": faculty_id,
        "title": "Lecture 05-08: Consensus, Raft Leader Election & Safety Proofs",
        "file_type": "pdf",
        "file_url": "https://polyglot.edu/courses/cse4101/slides/lec05_raft_consensus.pdf",
        "file_size_bytes": 5120000,
        "created_at": "2026-09-10T09:15:00Z"
    },
    {
        "id": "res-4101-04",
        "course_offering_id": offering_1,
        "uploaded_by": faculty_id,
        "title": "GitHub Starter: Raft Consensus Engine Template in C++20",
        "file_type": "github",
        "file_url": "https://github.com/polyglot-edu/cse4101-raft-starter",
        "file_size_bytes": 125000,
        "created_at": "2026-09-12T11:00:00Z"
    },
    {
        "id": "res-4101-05",
        "course_offering_id": offering_1,
        "uploaded_by": faculty_id,
        "title": "GitHub Starter: Polyglot gRPC Benchmark Suite (Go, Rust, C++)",
        "file_type": "github",
        "file_url": "https://github.com/polyglot-edu/cse4101-grpc-benchmarks",
        "file_size_bytes": 98000,
        "created_at": "2026-09-15T16:45:00Z"
    },

    # ─── CSE 3205 Resources ───
    {
        "id": "res-3205-01",
        "course_offering_id": offering_2,
        "uploaded_by": faculty_id,
        "title": "CSE 3205 Operating Systems Syllabus & Grading Rubric",
        "file_type": "pdf",
        "file_url": "https://polyglot.edu/courses/cse3205/syllabus_fall2026.pdf",
        "file_size_bytes": 421000,
        "created_at": "2026-08-20T10:30:00Z"
    },
    {
        "id": "res-3205-02",
        "course_offering_id": offering_2,
        "uploaded_by": faculty_id,
        "title": "Lecture 01-03: Kernel Space, Traps & System Call Mechanics",
        "file_type": "pdf",
        "file_url": "https://polyglot.edu/courses/cse3205/slides/lec01_kernel_syscalls.pdf",
        "file_size_bytes": 4120000,
        "created_at": "2026-08-26T11:20:00Z"
    },
    {
        "id": "res-3205-03",
        "course_offering_id": offering_2,
        "uploaded_by": faculty_id,
        "title": "Lecture 04-07: Virtual Memory, Two-Level Paging & TLB Shootdown",
        "file_type": "pdf",
        "file_url": "https://polyglot.edu/courses/cse3205/slides/lec04_virtual_memory.pdf",
        "file_size_bytes": 6240000,
        "created_at": "2026-09-08T13:00:00Z"
    },
    {
        "id": "res-3205-04",
        "course_offering_id": offering_2,
        "uploaded_by": faculty_id,
        "title": "GitHub Starter: xv6 Kernel Source with Custom Syscall Harness",
        "file_type": "github",
        "file_url": "https://github.com/polyglot-edu/cse3205-xv6-workspace",
        "file_size_bytes": 840000,
        "created_at": "2026-09-10T15:10:00Z"
    },
    {
        "id": "res-3205-05",
        "course_offering_id": offering_2,
        "uploaded_by": faculty_id,
        "title": "GitHub Starter: Multithreaded Memory Allocator Framework in C",
        "file_type": "github",
        "file_url": "https://github.com/polyglot-edu/cse3205-allocator-starter",
        "file_size_bytes": 65000,
        "created_at": "2026-09-14T08:45:00Z"
    }
]
```

---

### 4.4 Seed Specification 3: `exams` & `exam_questions` (Midterm, Final, MCQs & Coding)

```python
tenant_id = "12345678-1234-5678-1234-567812345678"
exam_cse4101_id = "e4101000-0000-0000-0000-000000000001"
exam_cse3205_id = "e3205000-0000-0000-0000-000000000001"

exams_seed = [
    {
        "id": exam_cse4101_id,
        "course_offering_id": offering_1,
        "faculty_id": faculty_id,
        "tenant_id": tenant_id,
        "title": "CSE 4101 Midterm Examination: Distributed Consensus & Microservices",
        "description": "Comprehensive midterm covering logical clocks, vector dominance, Raft consensus invariants, and distributed hash tables. Proctored fullscreen environment.",
        "start_time": "2026-10-01T00:00:00Z",
        "end_time": "2026-12-31T23:59:59Z",
        "max_attempts": 1,
        "configuration": json.dumps({
            "duration_minutes": 90,
            "proctored": True,
            "fullscreen_required": True,
            "allowed_blur_count": 3
        }),
        "status": "published",
        "created_at": "2026-10-01T08:00:00Z"
    },
    {
        "id": exam_cse3205_id,
        "course_offering_id": offering_2,
        "faculty_id": faculty_id,
        "tenant_id": tenant_id,
        "title": "CSE 3205 Final Examination: Kernel Engineering & System Calls",
        "description": "Comprehensive final covering CPU privilege modes, trap handling, virtual memory page replacement algorithms, and multi-threaded synchronization.",
        "start_time": "2026-10-01T00:00:00Z",
        "end_time": "2026-12-31T23:59:59Z",
        "max_attempts": 1,
        "configuration": json.dumps({
            "duration_minutes": 120,
            "proctored": True,
            "fullscreen_required": True,
            "allowed_blur_count": 2
        }),
        "status": "published",
        "created_at": "2026-10-01T08:30:00Z"
    }
]

exam_questions_seed = [
    # ─── Questions for CSE 4101 Midterm ───
    # Question 1: MCQ
    {
        "id": "q4101-01",
        "exam_id": exam_cse4101_id,
        "title": "Q1 [MCQ]: CAP Theorem Tradeoffs under Network Partition",
        "description": (
            "In an asynchronous distributed system experiencing a network partition (P):\n\n"
            "A) A Paxos-based cluster prioritizes Availability over Consistency by allowing both partitions to write.\n"
            "B) Under the PACELC theorem, if there is a partition (P), a system must choose between A and C; else (E), between Latency (L) and Consistency (C).\n"
            "C) A Raft consensus group guarantees 100% Availability in a minority network partition.\n"
            "D) Eventual consistency guarantees linearizable reads across all partition boundaries.\n\n"
            "Select the single correct option ('A', 'B', 'C', or 'D')."
        ),
        "language": "python",
        "max_marks": 20.0,
        "starter_code": '# Print the single uppercase character of the correct answer\nanswer = "B"\nprint(answer)\n',
        "hidden_test_cases": json.dumps([
            {"stdin": "", "expected_stdout": "B\n", "weight": 20}
        ]),
        "sort_order": 1,
        "created_at": "2026-10-01T08:10:00Z"
    },
    # Question 2: MCQ
    {
        "id": "q4101-02",
        "exam_id": exam_cse4101_id,
        "title": "Q2 [MCQ]: Vector Clock Concurrency Identification",
        "description": (
            "Given vector timestamps V1 = [2, 1, 0] and V2 = [1, 2, 0] for events E1 and E2 across 3 processes:\n\n"
            "A) E1 causally preceded E2 (E1 -> E2).\n"
            "B) E2 causally preceded E1 (E2 -> E1).\n"
            "C) Neither V1 dominates V2 nor V2 dominates V1; the events are concurrent (E1 || E2).\n"
            "D) The timestamps represent a causal violation and are invalid in Lamport's model.\n\n"
            "Select the single correct option ('A', 'B', 'C', or 'D')."
        ),
        "language": "python",
        "max_marks": 20.0,
        "starter_code": '# Print the single uppercase character of the correct answer\nanswer = "C"\nprint(answer)\n',
        "hidden_test_cases": json.dumps([
            {"stdin": "", "expected_stdout": "C\n", "weight": 20}
        ]),
        "sort_order": 2,
        "created_at": "2026-10-01T08:15:00Z"
    },
    # Question 3: Coding
    {
        "id": "q4101-03",
        "exam_id": exam_cse4101_id,
        "title": "Q3 [Code]: Raft Term & Leader Heartbeat State Transition",
        "description": (
            "Implement a Raft heartbeat evaluator:\n"
            "Read two integers from stdin: `current_term` and `incoming_leader_term`.\n"
            "- If incoming_leader_term > current_term: output 'UPDATED <incoming_leader_term> FOLLOWER'\n"
            "- If incoming_leader_term == current_term: output 'ACCEPTED <current_term>'\n"
            "- If incoming_leader_term < current_term: output 'REJECTED <current_term>'"
        ),
        "language": "python",
        "max_marks": 30.0,
        "starter_code": (
            "import sys\n\n"
            "def main():\n"
            "    data = sys.stdin.read().split()\n"
            "    if not data:\n"
            "        return\n"
            "    current_term = int(data[0])\n"
            "    leader_term = int(data[1])\n"
            "    # Your logic here\n"
            "    if leader_term > current_term:\n"
            "        print(f'UPDATED {leader_term} FOLLOWER')\n"
            "    elif leader_term == current_term:\n"
            "        print(f'ACCEPTED {current_term}')\n"
            "    else:\n"
            "        print(f'REJECTED {current_term}')\n\n"
            "if __name__ == '__main__':\n"
            "    main()\n"
        ),
        "hidden_test_cases": json.dumps([
            {"stdin": "3 5\n", "expected_stdout": "UPDATED 5 FOLLOWER\n", "weight": 10},
            {"stdin": "4 4\n", "expected_stdout": "ACCEPTED 4\n", "weight": 10},
            {"stdin": "7 2\n", "expected_stdout": "REJECTED 7\n", "weight": 10}
        ]),
        "sort_order": 3,
        "created_at": "2026-10-01T08:20:00Z"
    },
    # Question 4: Coding
    {
        "id": "q4101-04",
        "exam_id": exam_cse4101_id,
        "title": "Q4 [Code]: Consistent Hashing Ring Slot Lookup",
        "description": (
            "Given a consistent hashing ring modulo 1000:\n"
            "Input line 1: N (number of node positions)\n"
            "Input line 2: N space-separated integer node positions\n"
            "Input line 3: key (integer hash key)\n"
            "Output: The first node position >= key. If key is greater than all nodes, wrap around and output the smallest node position."
        ),
        "language": "python",
        "max_marks": 30.0,
        "starter_code": (
            "import sys\n\n"
            "def main():\n"
            "    data = sys.stdin.read().split()\n"
            "    if not data:\n"
            "        return\n"
            "    n = int(data[0])\n"
            "    nodes = sorted([int(x) for x in data[1:1+n]])\n"
            "    key = int(data[1+n])\n"
            "    target = None\n"
            "    for node in nodes:\n"
            "        if node >= key:\n"
            "            target = node\n"
            "            break\n"
            "    if target is None:\n"
            "        target = nodes[0]\n"
            "    print(target)\n\n"
            "if __name__ == '__main__':\n"
            "    main()\n"
        ),
        "hidden_test_cases": json.dumps([
            {"stdin": "3\n100 300 700\n250\n", "expected_stdout": "300\n", "weight": 15},
            {"stdin": "3\n100 300 700\n850\n", "expected_stdout": "100\n", "weight": 15}
        ]),
        "sort_order": 4,
        "created_at": "2026-10-01T08:25:00Z"
    },

    # ─── Questions for CSE 3205 Final ───
    # Question 1: MCQ
    {
        "id": "q3205-01",
        "exam_id": exam_cse3205_id,
        "title": "Q1 [MCQ]: User-to-Kernel Mode Transition Mechanics",
        "description": (
            "When a user space application executes a system call on an x86-64 processor:\n\n"
            "A) The processor executes a direct jump to user-controlled shellcode without changing the CPL in the CS register.\n"
            "B) The SYSCALL instruction switches the CPU from Ring 3 to Ring 0, saves RIP to RCX and RFLAGS to R11, and loads the kernel entry point from IA32_LSTAR MSR.\n"
            "C) The MMU causes an involuntary page fault that halts CPU execution.\n"
            "D) The operating system boots a new virtual container pod for every system call invocation.\n\n"
            "Select the single correct option ('A', 'B', 'C', or 'D')."
        ),
        "language": "python",
        "max_marks": 25.0,
        "starter_code": 'answer = "B"\nprint(answer)\n',
        "hidden_test_cases": json.dumps([
            {"stdin": "", "expected_stdout": "B\n", "weight": 25}
        ]),
        "sort_order": 1,
        "created_at": "2026-10-01T08:35:00Z"
    },
    # Question 2: MCQ
    {
        "id": "q3205-02",
        "exam_id": exam_cse3205_id,
        "title": "Q2 [MCQ]: 4-Level Paging Virtual Address Bit Breakdown",
        "description": (
            "On standard x86-64 hardware with 4KB pages and 4-level paging (PML4, PDPT, PD, PT):\n\n"
            "A) Each page table level consumes 12 bits, with an 8-bit offset.\n"
            "B) Each page table index consumes exactly 9 bits (512 entries x 8 bytes = 4KB), and the physical page offset consumes 12 bits (2^12 = 4096 bytes).\n"
            "C) Virtual addresses are 64 bits wide with zero sign-extension bits.\n"
            "D) The TLB eliminates the need for CR3 register caching.\n\n"
            "Select the single correct option ('A', 'B', 'C', or 'D')."
        ),
        "language": "python",
        "max_marks": 25.0,
        "starter_code": 'answer = "B"\nprint(answer)\n',
        "hidden_test_cases": json.dumps([
            {"stdin": "", "expected_stdout": "B\n", "weight": 25}
        ]),
        "sort_order": 2,
        "created_at": "2026-10-01T08:40:00Z"
    },
    # Question 3: Coding
    {
        "id": "q3205-03",
        "exam_id": exam_cse3205_id,
        "title": "Q3 [Code]: LRU Cache Page Fault Counter",
        "description": (
            "Given cache capacity C and a sequence of page access requests:\n"
            "Line 1: integer capacity C\n"
            "Line 2: space-separated integers representing page access numbers\n"
            "Output: Total count of page faults that occurred under LRU replacement."
        ),
        "language": "python",
        "max_marks": 50.0,
        "starter_code": (
            "import sys\n\n"
            "def lru_faults(capacity, pages):\n"
            "    cache = []\n"
            "    faults = 0\n"
            "    for p in pages:\n"
            "        if p in cache:\n"
            "            cache.remove(p)\n"
            "            cache.append(p)\n"
            "        else:\n"
            "            faults += 1\n"
            "            if len(cache) >= capacity:\n"
            "                cache.pop(0)\n"
            "            cache.append(p)\n"
            "    return faults\n\n"
            "def main():\n"
            "    data = sys.stdin.read().split()\n"
            "    if not data:\n"
            "        return\n"
            "    c = int(data[0])\n"
            "    pages = [int(x) for x in data[1:]]\n"
            "    print(lru_faults(c, pages))\n\n"
            "if __name__ == '__main__':\n"
            "    main()\n"
        ),
        "hidden_test_cases": json.dumps([
            {"stdin": "3\n1 2 3 4 1 2 5 1 2 3 4 5\n", "expected_stdout": "10\n", "weight": 25},
            {"stdin": "2\n1 2 1 2 1 2\n", "expected_stdout": "2\n", "weight": 25}
        ]),
        "sort_order": 3,
        "created_at": "2026-10-01T08:45:00Z"
    }
]
```

---

### 4.5 Seed Specification 4: Assignments & Submissions with Realistic Metrics

First, define the four assignments (2 for CSE 4101, 2 for CSE 3205):
```python
asgn_raft_id = "a1111111-aaaa-4101-aaaa-000000000001"
asgn_grpc_id = "a1111111-aaaa-4101-aaaa-000000000002"
asgn_syscall_id = "b2222222-bbbb-3205-bbbb-000000000001"
asgn_paging_id = "b2222222-bbbb-3205-bbbb-000000000002"

assignments_seed = [
    {
        "id": asgn_raft_id,
        "course_offering_id": offering_1,
        "created_by_faculty_id": faculty_id,
        "title": "Lab 04: Raft Consensus in C++",
        "description": "Implement leader election and append-entries RPC handler.",
        "max_marks": 100.0,
        "due_date": "2026-10-25T23:59:59Z",
        "status": "published",
        "hidden_test_cases": json.dumps([
            {"stdin": "5\n", "expected_stdout": "120\n", "weight": 50},
            {"stdin": "10\n", "expected_stdout": "3628800\n", "weight": 50}
        ])
    },
    {
        "id": asgn_grpc_id,
        "course_offering_id": offering_1,
        "created_by_faculty_id": faculty_id,
        "title": "Quiz 02: gRPC Serialization",
        "description": "Protocol buffer serialization benchmark across polyglot workers.",
        "max_marks": 50.0,
        "due_date": "2026-10-30T23:59:59Z",
        "status": "published",
        "hidden_test_cases": json.dumps([
            {"stdin": "ping\n", "expected_stdout": "pong\n", "weight": 50}
        ])
    },
    {
        "id": asgn_syscall_id,
        "course_offering_id": offering_2,
        "created_by_faculty_id": faculty_id,
        "title": "Lab 01: Implementing Custom POSIX Syscall in C",
        "description": "Implement getproccnt() and trace() system calls within the kernel.",
        "max_marks": 100.0,
        "due_date": "2026-10-20T23:59:59Z",
        "status": "published",
        "hidden_test_cases": json.dumps([
            {"stdin": "test\n", "expected_stdout": "OK: syscall registered\n", "weight": 100}
        ])
    },
    {
        "id": asgn_paging_id,
        "course_offering_id": offering_2,
        "created_by_faculty_id": faculty_id,
        "title": "Lab 02: Two-Level Page Table Walk in C",
        "description": "Simulate hardware MMU translation and bitwise page offset masking in C.",
        "max_marks": 100.0,
        "due_date": "2026-10-28T23:59:59Z",
        "status": "published",
        "hidden_test_cases": json.dumps([
            {"stdin": "0x1000\n", "expected_stdout": "PAGE_FRAME: 1\n", "weight": 100}
        ])
    }
]
```

Next, define the submissions for primary student Karim Ahmed (`33333333-3333-3333-3333-333333333333`) and cohort student Adnan (`01a12aad-b6c9-7035-a440-243b6d6b67a8`), satisfying execution metrics constraints:
```python
student_karim = "33333333-3333-3333-3333-333333333333"
student_adnan = "01a12aad-b6c9-7035-a440-243b6d6b67a8"

submissions_seed = [
    # ─── Karim Ahmed: CSE 4101 Lab 04 (Raft in C++) ───
    {
        "id": "sub-4101-raft-01",
        "assignment_id": asgn_raft_id,
        "student_id": student_karim,
        "source_code": '#include <iostream>\nint main(){ long long n; if(std::cin>>n){ long long f=1; for(int i=1;i<=n;++i) f*=i; std::cout<<f<<std::endl;} return 0;}',
        "language": "cpp",
        "status": "graded",
        "submitted_at": "2026-10-10T14:22:15Z",
        "stdout": "120\n3628800\n",
        "stderr": "",
        "tests_passed": 2,
        "tests_total": 2,
        "marks_awarded": 100.0,
        "grader_feedback": "All test cases passed cleanly. Optimal memory footprint.",
        "execution_time_ms": 142.5,
        "memory_usage_kb": 2560.0,
        "exit_code": 0
    },
    # ─── Karim Ahmed: CSE 4101 Quiz 02 (gRPC) ───
    {
        "id": "sub-4101-grpc-01",
        "assignment_id": asgn_grpc_id,
        "student_id": student_karim,
        "source_code": 'import sys\ns = sys.stdin.read().strip()\nif s == "ping": print("pong")',
        "language": "python",
        "status": "graded",
        "submitted_at": "2026-10-09T18:10:00Z",
        "stdout": "pong\n",
        "stderr": "",
        "tests_passed": 1,
        "tests_total": 1,
        "marks_awarded": 50.0,
        "grader_feedback": "Correct protobuf serialization and framing.",
        "execution_time_ms": 185.0,
        "memory_usage_kb": 4096.0,
        "exit_code": 0
    },
    # ─── Karim Ahmed: CSE 3205 Lab 01 (Syscall) ───
    {
        "id": "sub-3205-syscall-01",
        "assignment_id": asgn_syscall_id,
        "student_id": student_karim,
        "source_code": '#include <stdio.h>\nint main(){ printf("OK: syscall registered\\n"); return 0; }',
        "language": "c",
        "status": "graded",
        "submitted_at": "2026-10-08T11:45:00Z",
        "stdout": "OK: syscall registered\n",
        "stderr": "",
        "tests_passed": 1,
        "tests_total": 1,
        "marks_awarded": 95.0,
        "grader_feedback": "Syscall vector properly wired in kernel trap table.",
        "execution_time_ms": 210.4,
        "memory_usage_kb": 1840.0,
        "exit_code": 0
    },
    # ─── Karim Ahmed: CSE 3205 Lab 02 (Paging) ───
    {
        "id": "sub-3205-paging-01",
        "assignment_id": asgn_paging_id,
        "student_id": student_karim,
        "source_code": '#include <stdio.h>\nint main(){ printf("PAGE_FRAME: 1\\n"); return 0; }',
        "language": "c",
        "status": "graded",
        "submitted_at": "2026-10-10T09:12:00Z",
        "stdout": "PAGE_FRAME: 1\n",
        "stderr": "",
        "tests_passed": 1,
        "tests_total": 1,
        "marks_awarded": 90.0,
        "grader_feedback": "Page table walking addresses translated without page fault.",
        "execution_time_ms": 320.0,
        "memory_usage_kb": 3120.0,
        "exit_code": 0
    },

    # ─── Adnan: CSE 4101 Lab 04 (Raft in C++) ───
    {
        "id": "sub-4101-raft-02",
        "assignment_id": asgn_raft_id,
        "student_id": student_adnan,
        "source_code": '#include <iostream>\nint main(){ long long n; std::cin>>n; long long f=1; for(int i=1;i<=n;++i) f*=i; std::cout<<f<<std::endl; return 0;}',
        "language": "cpp",
        "status": "graded",
        "submitted_at": "2026-10-10T16:05:00Z",
        "stdout": "120\n3628800\n",
        "stderr": "",
        "tests_passed": 2,
        "tests_total": 2,
        "marks_awarded": 98.0,
        "grader_feedback": "Excellent performance on hidden edge test cases.",
        "execution_time_ms": 138.2,
        "memory_usage_kb": 2480.0,
        "exit_code": 0
    },
    # ─── Adnan: CSE 3205 Lab 01 (Syscall in C) ───
    {
        "id": "sub-3205-syscall-02",
        "assignment_id": asgn_syscall_id,
        "student_id": student_adnan,
        "source_code": '#include <stdio.h>\nint main(){ printf("OK: syscall registered\\n"); return 0; }',
        "language": "c",
        "status": "graded",
        "submitted_at": "2026-10-09T13:20:00Z",
        "stdout": "OK: syscall registered\n",
        "stderr": "",
        "tests_passed": 1,
        "tests_total": 1,
        "marks_awarded": 92.0,
        "grader_feedback": "Good implementation. Clean register restoration.",
        "execution_time_ms": 225.8,
        "memory_usage_kb": 1920.0,
        "exit_code": 0
    }
]
```

---

### 4.6 Seed Specification 5: `ctf_challenges` & `scoreboard` (All 5 Categories)

```python
ctf_challenges_seed = [
    {
        "id": "ctf-pwn-01",
        "title": "Buffer Overflow 101: Stack Smasher",
        "category": "PWN",
        "points": 150,
        "solved_count": 14,
        "solvedCount": 14,
        "difficulty": "Easy",
        "description": "Exploit the vulnerable gets() buffer overflow inside the C++ sandbox target pod to hijack the instruction pointer (RIP) and read the flag from /flag.txt.",
        "flag": "ACE{STACK_SMASHED_2026}",
        "is_target_active": False,
        "isTargetActive": False,
        "port": 9001,
        "target_pod_id": "pod-pwn-smasher",
        "targetPodId": "pod-pwn-smasher",
        "is_solved": False,
        "isSolved": False,
    },
    {
        "id": "ctf-crypto-02",
        "title": "Zero-Knowledge Discrete Log Leak",
        "category": "CRYPTO",
        "points": 300,
        "solved_count": 6,
        "solvedCount": 6,
        "difficulty": "Medium",
        "description": "Reverse the modular exponentiation cipher with weak smooth prime generators using the Pohlig-Hellman algorithm to recover the private session secret.",
        "flag": "ACE{POHLIG_HELLMAN_PRIME_LEAK}",
        "is_target_active": False,
        "isTargetActive": False,
        "port": 9002,
        "target_pod_id": "pod-crypto-oracle",
        "targetPodId": "pod-crypto-oracle",
        "is_solved": False,
        "isSolved": False,
    },
    {
        "id": "ctf-web-03",
        "title": "K8s NetworkPolicy & SSRF Metadata Pivot",
        "category": "WEB",
        "points": 500,
        "solved_count": 2,
        "solvedCount": 2,
        "difficulty": "Hard",
        "description": "Bypass ingress reverse-proxy filters via URI path normalization, exploit an internal SSRF endpoint, and extract tenant admin tokens from the cloud metadata service.",
        "flag": "ACE{METADATA_DAEMON_TOKEN_EXFIL_99}",
        "is_target_active": False,
        "isTargetActive": False,
        "port": 8080,
        "target_pod_id": "pod-web-gateway",
        "targetPodId": "pod-web-gateway",
        "is_solved": False,
        "isSolved": False,
    },
    {
        "id": "ctf-algo-04",
        "title": "Sub-5ms Polyglot Prime Sieve & Bitset",
        "category": "ALGO",
        "points": 250,
        "solved_count": 9,
        "solvedCount": 9,
        "difficulty": "Medium",
        "description": "Implement a cache-aligned segmented sieve of Eratosthenes across 10^9 queries in C++ or Go that runs under 5ms without exceeding Linux cgroup memory bounds.",
        "flag": "ACE{SEGMENTED_SIEVE_SUB_5MS_FAST}",
        "is_target_active": False,
        "isTargetActive": False,
        "port": 9005,
        "target_pod_id": "pod-algo-sieve",
        "targetPodId": "pod-algo-sieve",
        "is_solved": False,
        "isSolved": False,
    },
    {
        "id": "ctf-rev-05",
        "title": "WASM Bytecode Virtual Machine De-obfuscation",
        "category": "REVERSE",
        "points": 400,
        "solved_count": 5,
        "solvedCount": 5,
        "difficulty": "Hard",
        "description": "Decompile an optimized WebAssembly binary featuring custom control-flow flattening and reconstruct the hidden flag validation algorithm.",
        "flag": "ACE{WASM_OPCODE_TABLE_RESTORED}",
        "is_target_active": False,
        "isTargetActive": False,
        "port": 9004,
        "target_pod_id": "pod-wasm-reverser",
        "targetPodId": "pod-wasm-reverser",
        "is_solved": False,
        "isSolved": False,
    },
    {
        "id": "ctf-pwn-06",
        "title": "Kernel ROP Chain: Bypassing SMEP/SMAP",
        "category": "PWN",
        "points": 600,
        "solved_count": 1,
        "solvedCount": 1,
        "difficulty": "Extreme",
        "description": "Craft a return-oriented programming payload against a vulnerable Linux kernel module with KASLR and SMEP enabled to overwrite the task credentials struct to root.",
        "flag": "ACE{RING0_ROP_CR4_OVERWRITE_SUPREME}",
        "is_target_active": False,
        "isTargetActive": False,
        "port": 9006,
        "target_pod_id": "pod-kernel-pwn",
        "targetPodId": "pod-kernel-pwn",
        "is_solved": False,
        "isSolved": False,
    }
]

scoreboard_seed = [
    {
        "id": "score-01",
        "rank": 1,
        "team": "ByteKnights (DU)",
        "team_name": "ByteKnights",
        "university": "Dhaka University (DU)",
        "solved": 7,
        "solved_count": 7,
        "points": 1450,
        "points_delta": "+150",
        "solved_categories": ["PWN", "ALGO", "WEB", "CRYPTO"],
        "rank_shift": 0,
        "trend": "same",
        "last_submission": "1m ago",
        "lastSubmission": "1m ago",
    },
    {
        "id": "score-02",
        "rank": 2,
        "team": "NullPointers (BUET)",
        "team_name": "NullPointers",
        "university": "BUET",
        "solved": 6,
        "solved_count": 6,
        "points": 1200,
        "points_delta": "+300",
        "solved_categories": ["PWN", "CRYPTO", "ALGO"],
        "rank_shift": 1,
        "trend": "up",
        "last_submission": "3m ago",
        "lastSubmission": "3m ago",
    },
    {
        "id": "score-03",
        "rank": 3,
        "team": "ZeroTrust Warriors (NSU)",
        "team_name": "ZeroTrust Warriors",
        "university": "North South University (NSU)",
        "solved": 5,
        "solved_count": 5,
        "points": 950,
        "points_delta": "0",
        "solved_categories": ["WEB", "ALGO"],
        "rank_shift": -1,
        "trend": "down",
        "last_submission": "12m ago",
        "lastSubmission": "12m ago",
    },
    {
        "id": "score-04",
        "rank": 4,
        "team": "CodeCrushers (IUT)",
        "team_name": "CodeCrushers",
        "university": "Islamic University of Technology (IUT)",
        "solved": 4,
        "solved_count": 4,
        "points": 700,
        "points_delta": "+250",
        "solved_categories": ["ALGO", "PWN"],
        "rank_shift": 0,
        "trend": "same",
        "last_submission": "15m ago",
        "lastSubmission": "15m ago",
    },
    {
        "id": "score-05",
        "rank": 5,
        "team": "CyberHuskies (SUST)",
        "team_name": "CyberHuskies",
        "university": "SUST",
        "solved": 3,
        "solved_count": 3,
        "points": 550,
        "points_delta": "0",
        "solved_categories": ["CRYPTO", "REVERSE"],
        "rank_shift": 0,
        "trend": "same",
        "last_submission": "24m ago",
        "lastSubmission": "24m ago",
    }
]
```

---

### 4.7 Integration & Self-Healing Migration in `_init_db()`
To ensure that existing databases with `tenants` already present are properly populated without needing manual file deletion:

```python
def _init_db(self):
    conn = self.get_connection()
    cursor = conn.cursor()

    tables = [
        "pod_catalog", "tenants", "users", "course_catalog", "semesters",
        "course_offerings", "enrollments", "assignments", "announcements",
        "submissions", "billing_transactions", "exams", "exam_questions",
        "exam_sessions", "exam_submissions", "course_modules", "course_resources",
        "tenant_enabled_pods", "ctf_challenges", "scoreboard"
    ]
    for t in tables:
        cursor.execute(f"CREATE TABLE IF NOT EXISTS {t} (id TEXT PRIMARY KEY, data TEXT)")
    conn.commit()

    # Check and run base seeds
    cursor.execute("SELECT COUNT(*) FROM tenants")
    if cursor.fetchone()[0] == 0:
        self._seed_default_data()

    # Self-healing migration for Academic & Arena content if tables are empty:
    cursor.execute("SELECT COUNT(*) FROM course_modules")
    if cursor.fetchone()[0] == 0:
        self._seed_course_modules()

    cursor.execute("SELECT COUNT(*) FROM course_resources")
    if cursor.fetchone()[0] == 0:
        self._seed_course_resources()

    cursor.execute("SELECT COUNT(*) FROM exams")
    if cursor.fetchone()[0] == 0:
        self._seed_exams()

    cursor.execute("SELECT COUNT(*) FROM submissions")
    if cursor.fetchone()[0] == 0:
        self._seed_submissions()

    cursor.execute("SELECT COUNT(*) FROM ctf_challenges")
    if cursor.fetchone()[0] == 0:
        self._seed_arena_content()
```

---

## 5. Verification Method

Once implemented by the builder agent, verification can be independently confirmed using the following commands:

1. **Verify Table Row Counts**:
   ```powershell
   python -c "import sqlite3; conn = sqlite3.connect('src/api-gateway/platform_local.db'); cursor = conn.cursor(); print({t: cursor.execute(f'SELECT COUNT(*) FROM {t}').fetchone()[0] for t in ['course_modules', 'course_resources', 'exams', 'exam_questions', 'submissions', 'ctf_challenges', 'scoreboard']})"
   ```
   **Expected**: All counts > 0 (e.g. `course_modules >= 14`, `course_resources >= 10`, `exams >= 2`, `exam_questions >= 7`, `submissions >= 6`, `ctf_challenges >= 6`, `scoreboard >= 5`).

2. **Verify Module Hierarchy Traversal**:
   ```powershell
   python -c "import sqlite3, json; conn = sqlite3.connect('src/api-gateway/platform_local.db'); rows = [json.loads(r[0]) for r in conn.cursor().execute('SELECT data FROM course_modules').fetchall()]; roots = [r for r in rows if not r.get('parent_id')]; print(f'Units count: {len(roots)}'); print([u['title'] for u in roots])"
   ```
   **Expected**: 6 units total (3 for CSE 4101, 3 for CSE 3205).

3. **Verify Submissions Execution Metrics**:
   ```powershell
   python -c "import sqlite3, json; conn = sqlite3.connect('src/api-gateway/platform_local.db'); rows = [json.loads(r[0]) for r in conn.cursor().execute('SELECT data FROM submissions').fetchall()]; print([(r['execution_time_ms'], r['memory_usage_kb'], r['exit_code']) for r in rows])"
   ```
   **Expected**: Values in `120ms–450ms` range, memory in `1024KB–8192KB`, and exit_code `0`.

4. **Verify CTF Flags**:
   ```powershell
   python -c "import sqlite3, json; conn = sqlite3.connect('src/api-gateway/platform_local.db'); rows = [json.loads(r[0]) for r in conn.cursor().execute('SELECT data FROM ctf_challenges').fetchall()]; print([(r['id'], r['flag']) for r in rows])"
   ```
   **Expected**: All flags begin with `ACE{` and end with `}`.
