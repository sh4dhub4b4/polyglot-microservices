"""
Local Database Client for Polyglot Microservices Platform.
Provides a zero-cloud, 100% offline drop-in implementation of the Supabase PostgREST
fluent table query interface using persistent SQLite.
"""

import os
import sys
import json
import uuid
import sqlite3
import threading
from typing import Any, List, Optional, Union
from datetime import datetime, timezone
import bcrypt

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "..", "platform_local.db")
_lock = threading.Lock()


class QueryResponse:
    def __init__(self, data: List[dict], count: Optional[int] = None):
        self.data = data
        self.count = count if count is not None else len(data)


class LocalTableQuery:
    def __init__(self, client: "LocalSupabaseClient", table_name: str):
        self.client = client
        self.table_name = table_name
        self._action = "select"
        self._select_cols = "*"
        self._count = None
        self._filters = []
        self._orders = []
        self._limit = None
        self._insert_data = None
        self._update_data = None

    def select(self, cols: str = "*", count: Optional[str] = None):
        self._action = "select"
        self._select_cols = cols
        self._count = count
        return self

    def insert(self, data: Union[dict, List[dict]]):
        self._action = "insert"
        self._insert_data = data
        return self

    def update(self, data: dict):
        self._action = "update"
        self._update_data = data
        return self

    def delete(self):
        self._action = "delete"
        return self

    def eq(self, col: str, val: Any):
        v = str(val) if isinstance(val, uuid.UUID) else val
        self._filters.append(("eq", col, v))
        return self

    def neq(self, col: str, val: Any):
        v = str(val) if isinstance(val, uuid.UUID) else val
        self._filters.append(("neq", col, v))
        return self

    def in_(self, col: str, vals: List[Any]):
        v_list = [str(v) if isinstance(v, uuid.UUID) else v for v in vals]
        self._filters.append(("in", col, v_list))
        return self

    def order(self, col: str, desc: bool = False):
        self._orders.append((col, desc))
        return self

    def limit(self, n: int):
        self._limit = n
        return self

    def execute(self) -> QueryResponse:
        with _lock:
            conn = self.client.get_connection()
            cursor = conn.cursor()
            cursor.execute(f"CREATE TABLE IF NOT EXISTS {self.table_name} (id TEXT PRIMARY KEY, data TEXT)")

            if self._action == "insert":
                items = self._insert_data if isinstance(self._insert_data, list) else [self._insert_data]
                inserted_records = []
                for item in items:
                    record = dict(item)
                    row_id = str(record.get("id") or uuid.uuid4())
                    record["id"] = row_id
                    if "created_at" not in record:
                        record["created_at"] = datetime.now(timezone.utc).isoformat()
                    cursor.execute(
                        f"INSERT OR REPLACE INTO {self.table_name} (id, data) VALUES (?, ?)",
                        (row_id, json.dumps(record, default=str))
                    )
                    inserted_records.append(record)
                conn.commit()
                return QueryResponse(inserted_records, len(inserted_records))

            cursor.execute(f"SELECT data FROM {self.table_name}")
            raw_rows = cursor.fetchall()
            all_records = [json.loads(r[0]) for r in raw_rows]

            # Joins handling (e.g. course_offerings!inner(*))
            has_offering_join = "course_offerings" in self._select_cols
            offerings_map = {}
            if has_offering_join or any(f[1].startswith("course_offerings.") for f in self._filters):
                cursor.execute("SELECT data FROM course_offerings")
                for r in cursor.fetchall():
                    off_d = json.loads(r[0])
                    offerings_map[str(off_d["id"])] = off_d

            # Apply Filters
            filtered = []
            for r in all_records:
                match = True
                for ftype, col, val in self._filters:
                    # Nested join filter check
                    if col.startswith("course_offerings."):
                        sub_col = col.split(".", 1)[1]
                        off_id = str(r.get("course_offering_id") or "")
                        off_record = offerings_map.get(off_id, {})
                        r_val = off_record.get(sub_col)
                    else:
                        r_val = r.get(col)

                    # Value normalization
                    str_r_val = str(r_val) if r_val is not None else ""
                    str_val = str(val) if val is not None else ""

                    if ftype == "eq":
                        if str_r_val.lower() != str_val.lower():
                            match = False
                            break
                    elif ftype == "neq":
                        if str_r_val.lower() == str_val.lower():
                            match = False
                            break
                    elif ftype == "in":
                        val_str_list = [str(x).lower() for x in val]
                        if str_r_val.lower() not in val_str_list:
                            match = False
                            break
                if match:
                    # Attach join data if requested
                    if has_offering_join:
                        off_id = str(r.get("course_offering_id") or "")
                        r["course_offerings"] = offerings_map.get(off_id)
                    filtered.append(r)

            if self._action == "delete":
                for r in filtered:
                    cursor.execute(f"DELETE FROM {self.table_name} WHERE id = ?", (r["id"],))
                conn.commit()
                return QueryResponse(filtered, len(filtered))

            if self._action == "update":
                updated_records = []
                for r in filtered:
                    r.update(self._update_data)
                    if "updated_at" not in self._update_data:
                        r["updated_at"] = datetime.now(timezone.utc).isoformat()
                    cursor.execute(
                        f"UPDATE {self.table_name} SET data = ? WHERE id = ?",
                        (json.dumps(r, default=str), r["id"])
                    )
                    updated_records.append(r)
                conn.commit()
                return QueryResponse(updated_records, len(updated_records))

            # Ordering with numeric support
            for col, desc in self._orders:
                def _sort_key(x):
                    val = x.get(col)
                    if val is None:
                        return (0, 0, "")
                    try:
                        return (1, float(val), "")
                    except (ValueError, TypeError):
                        return (2, 0, str(val))
                filtered.sort(key=_sort_key, reverse=desc)

            total_count = len(filtered)
            if self._limit is not None:
                filtered = filtered[:self._limit]

            return QueryResponse(filtered, total_count if self._count else len(filtered))


# =============================================================================
# Deterministic Identifiers & Canonical Seed Dictionaries
# =============================================================================

TENANT_ID = "12345678-1234-5678-1234-567812345678"
FACULTY_ID = "22222222-2222-2222-2222-222222222222"
STUDENT_KARIM_ID = "33333333-3333-3333-3333-333333333333"
STUDENT_ADNAN_ID = "01a12aad-b6c9-7035-a440-243b6d6b67a8"
OFFERING_4101_ID = "aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa"  # CSE 4101
OFFERING_3205_ID = "bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb"  # CSE 3205

ASGN_RAFT_ID = "a1111111-aaaa-4101-aaaa-000000000001"
ASGN_GRPC_ID = "a1111111-aaaa-4101-aaaa-000000000002"
ASGN_SYSCALL_ID = "b2222222-bbbb-3205-bbbb-000000000001"
ASGN_PAGING_ID = "b2222222-bbbb-3205-bbbb-000000000002"

EXAM_4101_ID = "e4101000-0000-0000-0000-000000000001"
EXAM_3205_ID = "e3205000-0000-0000-0000-000000000001"

DEFAULT_MODULES = [
    # ─── CSE 4101: Distributed Systems & Microservices ───
    {
        "id": "41010000-0001-0000-0000-000000000000",
        "course_offering_id": OFFERING_4101_ID,
        "parent_id": None,
        "title": "Unit 1: Foundations of Distributed Systems & RPCs",
        "description": "Models of distributed computation, networking fallacies, and high-performance serialization.",
        "content_type": "unit",
        "sort_order": 1,
        "content": json.dumps({"credits_weight": 0.3, "estimated_hours": 12}),
    },
    {
        "id": "41010000-0001-0100-0000-000000000000",
        "course_offering_id": OFFERING_4101_ID,
        "parent_id": "41010000-0001-0000-0000-000000000000",
        "title": "Module 1.1: Logical Clocks & Causal Ordering",
        "description": "Lamport timestamps, vector clocks, happened-before relations, and matrix clocks.",
        "content_type": "module",
        "sort_order": 1,
        "content": json.dumps({"prerequisites": ["Networking Basics"]}),
    },
    {
        "id": "41010000-0001-0101-0000-000000000000",
        "course_offering_id": OFFERING_4101_ID,
        "parent_id": "41010000-0001-0100-0000-000000000000",
        "title": "Topic 1.1.1: Lamport Timestamps & Total Order",
        "description": "Mathematical formulation of partial vs total ordering across asynchronous nodes.",
        "content_type": "lesson",
        "sort_order": 1,
        "content": json.dumps({"reading_mins": 25, "slides_ref": "lec01_distributed_arch.pdf"}),
    },
    {
        "id": "41010000-0001-0102-0000-000000000000",
        "course_offering_id": OFFERING_4101_ID,
        "parent_id": "41010000-0001-0100-0000-000000000000",
        "title": "Topic 1.1.2: Vector Clocks in C++ Lab",
        "description": "Implement causally ordered message broadcast using vector clock arrays.",
        "content_type": "assignment",
        "sort_order": 2,
        "content": json.dumps({"starter_repo": "https://github.com/polyglot-edu/cse4101-grpc-benchmarks"}),
    },
    {
        "id": "41010000-0001-0103-0000-000000000000",
        "course_offering_id": OFFERING_4101_ID,
        "parent_id": "41010000-0001-0100-0000-000000000000",
        "title": "Topic 1.1.3: Causal Concurrency Diagnostic Quiz",
        "description": "Formative evaluation on vector timestamp dominance and concurrent event detection.",
        "content_type": "quiz",
        "sort_order": 3,
        "content": json.dumps({"questions_count": 5, "time_limit_mins": 15}),
    },
    {
        "id": "41010000-0001-0200-0000-000000000000",
        "course_offering_id": OFFERING_4101_ID,
        "parent_id": "41010000-0001-0000-0000-000000000000",
        "title": "Module 1.2: Remote Procedure Calls & Protocol Buffers",
        "description": "Zero-copy framing, gRPC HTTP/2 streams, and Protobuf schema evolution.",
        "content_type": "module",
        "sort_order": 2,
        "content": json.dumps({"tools": ["protoc", "grpc-tools"]}),
    },
    {
        "id": "41010000-0001-0201-0000-000000000000",
        "course_offering_id": OFFERING_4101_ID,
        "parent_id": "41010000-0001-0200-0000-000000000000",
        "title": "Topic 1.2.1: High-Throughput gRPC Streaming in Go",
        "description": "Bi-directional streaming RPCs with channel-based backpressure in Go 1.22.",
        "content_type": "lesson",
        "sort_order": 1,
        "content": json.dumps({"reading_mins": 35}),
    },
    {
        "id": "41010000-0002-0000-0000-000000000000",
        "course_offering_id": OFFERING_4101_ID,
        "parent_id": None,
        "title": "Unit 2: Consensus & Fault Tolerance",
        "description": "State machine replication, quorum systems, Raft leader election, and split-brain resolution.",
        "content_type": "unit",
        "sort_order": 2,
        "content": json.dumps({"credits_weight": 0.4, "estimated_hours": 16}),
    },
    {
        "id": "41010000-0002-0100-0000-000000000000",
        "course_offering_id": OFFERING_4101_ID,
        "parent_id": "41010000-0002-0000-0000-000000000000",
        "title": "Module 2.1: The Raft Consensus Algorithm",
        "description": "Decomposed consensus: leader election, log replication, safety invariants, and joint consensus.",
        "content_type": "module",
        "sort_order": 1,
        "content": json.dumps({"paper": "Ongaro & Ousterhout ATC 2014"}),
    },
    {
        "id": "41010000-0002-0101-0000-000000000000",
        "course_offering_id": OFFERING_4101_ID,
        "parent_id": "41010000-0002-0100-0000-000000000000",
        "title": "Topic 2.1.1: Leader Election & Heartbeat Safety",
        "description": "Randomized election timeouts, split-vote mitigation, and candidate term promotions.",
        "content_type": "lesson",
        "sort_order": 1,
        "content": json.dumps({"reading_mins": 40}),
    },
    {
        "id": "41010000-0002-0102-0000-000000000000",
        "course_offering_id": OFFERING_4101_ID,
        "parent_id": "41010000-0002-0100-0000-000000000000",
        "title": "Topic 2.1.2: Lab 04: Raft Consensus in C++",
        "description": "Full leader election and AppendEntries RPC implementation in modern C++.",
        "content_type": "assignment",
        "sort_order": 2,
        "content": json.dumps({"assignment_ref": "Lab 04: Raft Consensus in C++"}),
    },
    {
        "id": "41010000-0003-0000-0000-000000000000",
        "course_offering_id": OFFERING_4101_ID,
        "parent_id": None,
        "title": "Unit 3: Cloud-Native Microservices & Zero-Trust",
        "description": "Service mesh architecture, Envoy sidecars, mutual TLS (mTLS), and Kubernetes orchestrations.",
        "content_type": "unit",
        "sort_order": 3,
        "content": json.dumps({"credits_weight": 0.3, "estimated_hours": 10}),
    },
    {
        "id": "41010000-0003-0100-0000-000000000000",
        "course_offering_id": OFFERING_4101_ID,
        "parent_id": "41010000-0003-0000-0000-000000000000",
        "title": "Module 3.1: Zero-Trust Networking & Service Mesh",
        "description": "SPIFFE/SPIRE identity attestation, mTLS certificate rotation, and rate-limiting proxies.",
        "content_type": "module",
        "sort_order": 1,
        "content": json.dumps({"tools": ["Envoy", "Istio"]}),
    },
    {
        "id": "41010000-0003-0101-0000-000000000000",
        "course_offering_id": OFFERING_4101_ID,
        "parent_id": "41010000-0003-0100-0000-000000000000",
        "title": "Topic 3.1.1: Envoy Sidecar Traffic Interception",
        "description": "Configuring iptables REDIRECT rules and Envoy dynamic clusters via xDS API.",
        "content_type": "lesson",
        "sort_order": 1,
        "content": json.dumps({"reading_mins": 30}),
    },

    # ─── CSE 3205: Operating Systems & Kernels ───
    {
        "id": "32050000-0001-0000-0000-000000000000",
        "course_offering_id": OFFERING_3205_ID,
        "parent_id": None,
        "title": "Unit 1: Kernel Architecture & Process Management",
        "description": "Privilege levels, traps, hardware interrupts, process table scheduling, and context switching.",
        "content_type": "unit",
        "sort_order": 1,
        "content": json.dumps({"credits_weight": 0.35, "estimated_hours": 14}),
    },
    {
        "id": "32050000-0001-0100-0000-000000000000",
        "course_offering_id": OFFERING_3205_ID,
        "parent_id": "32050000-0001-0000-0000-000000000000",
        "title": "Module 1.1: System Calls & Trap Handling",
        "description": "x86-64 SYSCALL instruction, kernel stack pivoting, and register preservation in xv6.",
        "content_type": "module",
        "sort_order": 1,
        "content": json.dumps({"kernel": "xv6-riscv"}),
    },
    {
        "id": "32050000-0001-0101-0000-000000000000",
        "course_offering_id": OFFERING_3205_ID,
        "parent_id": "32050000-0001-0100-0000-000000000000",
        "title": "Topic 1.1.1: User vs Kernel Mode Transition",
        "description": "Hardware protection rings, IDT dispatch, and sys_call vector table routing.",
        "content_type": "lesson",
        "sort_order": 1,
        "content": json.dumps({"reading_mins": 30, "slides_ref": "lec01_kernel_syscalls.pdf"}),
    },
    {
        "id": "32050000-0001-0102-0000-000000000000",
        "course_offering_id": OFFERING_3205_ID,
        "parent_id": "32050000-0001-0100-0000-000000000000",
        "title": "Topic 1.1.2: Lab 01: Implementing Custom POSIX Syscall",
        "description": "Add a getproccnt() and trace() syscall into the kernel and test from user space.",
        "content_type": "assignment",
        "sort_order": 2,
        "content": json.dumps({"starter_repo": "https://github.com/polyglot-edu/cse3205-xv6-workspace"}),
    },
    {
        "id": "32050000-0002-0000-0000-000000000000",
        "course_offering_id": OFFERING_3205_ID,
        "parent_id": None,
        "title": "Unit 2: Virtual Memory & Page Tables",
        "description": "Paging architectures, multi-level page tables, TLB management, and page fault handling.",
        "content_type": "unit",
        "sort_order": 2,
        "content": json.dumps({"credits_weight": 0.35, "estimated_hours": 15}),
    },
    {
        "id": "32050000-0002-0100-0000-000000000000",
        "course_offering_id": OFFERING_3205_ID,
        "parent_id": "32050000-0002-0000-0000-000000000000",
        "title": "Module 2.1: Page Table Traversal & MMU",
        "description": "CR3 register loading, 4-level x86 page tables, huge pages, and TLB shootdown interrupts.",
        "content_type": "module",
        "sort_order": 1,
        "content": json.dumps({"arch": "x86-64"}),
    },
    {
        "id": "32050000-0002-0101-0000-000000000000",
        "course_offering_id": OFFERING_3205_ID,
        "parent_id": "32050000-0002-0100-0000-000000000000",
        "title": "Topic 2.1.1: Lab 02: Two-Level Page Table Walk in C",
        "description": "Simulate hardware MMU translation and bitwise page offset masking in C.",
        "content_type": "assignment",
        "sort_order": 1,
        "content": json.dumps({"starter_code": "pagemap.c"}),
    },
    {
        "id": "32050000-0003-0000-0000-000000000000",
        "course_offering_id": OFFERING_3205_ID,
        "parent_id": None,
        "title": "Unit 3: Concurrency, Futexes & File Systems",
        "description": "Kernel synchronization, spinlocks, reader-writer semaphores, inodes, and crash recovery.",
        "content_type": "unit",
        "sort_order": 3,
        "content": json.dumps({"credits_weight": 0.3, "estimated_hours": 12}),
    },
    {
        "id": "32050000-0003-0100-0000-000000000000",
        "course_offering_id": OFFERING_3205_ID,
        "parent_id": "32050000-0003-0000-0000-000000000000",
        "title": "Module 3.1: Kernel Lockless Concurrency",
        "description": "Memory barriers, compare-and-swap (CAS), RCU (Read-Copy-Update), and ticket spinlocks.",
        "content_type": "module",
        "sort_order": 1,
        "content": json.dumps({"reading_mins": 45}),
    },
    {
        "id": "32050000-0003-0101-0000-000000000000",
        "course_offering_id": OFFERING_3205_ID,
        "parent_id": "32050000-0003-0100-0000-000000000000",
        "title": "Topic 3.1.1: Lock-Free Ring Buffer Lab",
        "description": "Build an atomic single-producer single-consumer ring buffer in C11.",
        "content_type": "assignment",
        "sort_order": 1,
        "content": json.dumps({"starter_code": "ring_buffer.c"}),
    }
]

DEFAULT_RESOURCES = [
    # ─── CSE 4101 Resources ───
    {
        "id": "res-4101-01",
        "course_offering_id": OFFERING_4101_ID,
        "uploaded_by": FACULTY_ID,
        "title": "CSE 4101 Official Syllabus & Course Policy (Fall 2026)",
        "file_type": "pdf",
        "file_url": "https://polyglot.edu/courses/cse4101/syllabus_fall2026.pdf",
        "file_size_bytes": 485200,
        "created_at": "2026-08-20T10:00:00Z"
    },
    {
        "id": "res-4101-02",
        "course_offering_id": OFFERING_4101_ID,
        "uploaded_by": FACULTY_ID,
        "title": "Lecture 01-04: Distributed Systems Architecture & RPC Protocol Slides",
        "file_type": "pdf",
        "file_url": "https://polyglot.edu/courses/cse4101/slides/lec01_distributed_arch.pdf",
        "file_size_bytes": 3840120,
        "created_at": "2026-08-25T14:30:00Z"
    },
    {
        "id": "res-4101-03",
        "course_offering_id": OFFERING_4101_ID,
        "uploaded_by": FACULTY_ID,
        "title": "Lecture 05-08: Consensus, Raft Leader Election & Safety Proofs",
        "file_type": "pdf",
        "file_url": "https://polyglot.edu/courses/cse4101/slides/lec05_raft_consensus.pdf",
        "file_size_bytes": 5120000,
        "created_at": "2026-09-10T09:15:00Z"
    },
    {
        "id": "res-4101-04",
        "course_offering_id": OFFERING_4101_ID,
        "uploaded_by": FACULTY_ID,
        "title": "GitHub Starter: Raft Consensus Engine Template in C++20",
        "file_type": "github",
        "file_url": "https://github.com/polyglot-edu/cse4101-raft-starter",
        "file_size_bytes": 125000,
        "created_at": "2026-09-12T11:00:00Z"
    },
    {
        "id": "res-4101-05",
        "course_offering_id": OFFERING_4101_ID,
        "uploaded_by": FACULTY_ID,
        "title": "GitHub Starter: Polyglot gRPC Benchmark Suite (Go, Rust, C++)",
        "file_type": "github",
        "file_url": "https://github.com/polyglot-edu/cse4101-grpc-benchmarks",
        "file_size_bytes": 98000,
        "created_at": "2026-09-15T16:45:00Z"
    },

    # ─── CSE 3205 Resources ───
    {
        "id": "res-3205-01",
        "course_offering_id": OFFERING_3205_ID,
        "uploaded_by": FACULTY_ID,
        "title": "CSE 3205 Operating Systems Syllabus & Grading Rubric",
        "file_type": "pdf",
        "file_url": "https://polyglot.edu/courses/cse3205/syllabus_fall2026.pdf",
        "file_size_bytes": 421000,
        "created_at": "2026-08-20T10:30:00Z"
    },
    {
        "id": "res-3205-02",
        "course_offering_id": OFFERING_3205_ID,
        "uploaded_by": FACULTY_ID,
        "title": "Lecture 01-03: Kernel Space, Traps & System Call Mechanics",
        "file_type": "pdf",
        "file_url": "https://polyglot.edu/courses/cse3205/slides/lec01_kernel_syscalls.pdf",
        "file_size_bytes": 4120000,
        "created_at": "2026-08-26T11:20:00Z"
    },
    {
        "id": "res-3205-03",
        "course_offering_id": OFFERING_3205_ID,
        "uploaded_by": FACULTY_ID,
        "title": "Lecture 04-07: Virtual Memory, Two-Level Paging & TLB Shootdown",
        "file_type": "pdf",
        "file_url": "https://polyglot.edu/courses/cse3205/slides/lec04_virtual_memory.pdf",
        "file_size_bytes": 6240000,
        "created_at": "2026-09-08T13:00:00Z"
    },
    {
        "id": "res-3205-04",
        "course_offering_id": OFFERING_3205_ID,
        "uploaded_by": FACULTY_ID,
        "title": "GitHub Starter: xv6 Kernel Source with Custom Syscall Harness",
        "file_type": "github",
        "file_url": "https://github.com/polyglot-edu/cse3205-xv6-workspace",
        "file_size_bytes": 840000,
        "created_at": "2026-09-10T15:10:00Z"
    },
    {
        "id": "res-3205-05",
        "course_offering_id": OFFERING_3205_ID,
        "uploaded_by": FACULTY_ID,
        "title": "GitHub Starter: Multithreaded Memory Allocator Framework in C",
        "file_type": "github",
        "file_url": "https://github.com/polyglot-edu/cse3205-allocator-starter",
        "file_size_bytes": 65000,
        "created_at": "2026-09-14T08:45:00Z"
    }
]

DEFAULT_ASSIGNMENTS = [
    {
        "id": ASGN_RAFT_ID,
        "course_offering_id": OFFERING_4101_ID,
        "created_by_faculty_id": FACULTY_ID,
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
        "id": ASGN_GRPC_ID,
        "course_offering_id": OFFERING_4101_ID,
        "created_by_faculty_id": FACULTY_ID,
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
        "id": ASGN_SYSCALL_ID,
        "course_offering_id": OFFERING_3205_ID,
        "created_by_faculty_id": FACULTY_ID,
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
        "id": ASGN_PAGING_ID,
        "course_offering_id": OFFERING_3205_ID,
        "created_by_faculty_id": FACULTY_ID,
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

DEFAULT_SUBMISSIONS = [
    # ─── Karim Ahmed: CSE 4101 Lab 04 (Raft in C++) ───
    {
        "id": "sub-4101-raft-01",
        "assignment_id": ASGN_RAFT_ID,
        "student_id": STUDENT_KARIM_ID,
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
        "assignment_id": ASGN_GRPC_ID,
        "student_id": STUDENT_KARIM_ID,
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
        "assignment_id": ASGN_SYSCALL_ID,
        "student_id": STUDENT_KARIM_ID,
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
        "assignment_id": ASGN_PAGING_ID,
        "student_id": STUDENT_KARIM_ID,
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
        "assignment_id": ASGN_RAFT_ID,
        "student_id": STUDENT_ADNAN_ID,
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
        "assignment_id": ASGN_SYSCALL_ID,
        "student_id": STUDENT_ADNAN_ID,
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

DEFAULT_EXAMS = [
    {
        "id": EXAM_4101_ID,
        "course_offering_id": OFFERING_4101_ID,
        "faculty_id": FACULTY_ID,
        "tenant_id": TENANT_ID,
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
        "id": EXAM_3205_ID,
        "course_offering_id": OFFERING_3205_ID,
        "faculty_id": FACULTY_ID,
        "tenant_id": TENANT_ID,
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

DEFAULT_EXAM_QUESTIONS = [
    # ─── Questions for CSE 4101 Midterm ───
    {
        "id": "q4101-01",
        "exam_id": EXAM_4101_ID,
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
    {
        "id": "q4101-02",
        "exam_id": EXAM_4101_ID,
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
    {
        "id": "q4101-03",
        "exam_id": EXAM_4101_ID,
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
    {
        "id": "q4101-04",
        "exam_id": EXAM_4101_ID,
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
    {
        "id": "q3205-01",
        "exam_id": EXAM_3205_ID,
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
    {
        "id": "q3205-02",
        "exam_id": EXAM_3205_ID,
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
    {
        "id": "q3205-03",
        "exam_id": EXAM_3205_ID,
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

# 10 Reference CTF Challenges spanning Algo, PWN, Crypto, Reverse, Web
DEFAULT_CHALLENGES = [
    {
        "id": "ctf-01",
        "title": "Buffer Overflow 101: Stack Smasher",
        "category": "PWN",
        "points": 150,
        "difficulty": "Easy",
        "description": "Exploit the vulnerable gets() buffer overflow inside the C++ sandbox target pod to hijack the instruction pointer (RIP) and read the flag from /flag.txt.",
        "flag": "ACE{STACK_SMASHED_2026}",
        "solved_count": 14,
        "solvedCount": 14,
        "port": 9001,
        "docker_image": "eci-ctf-pwn-stack:latest",
        "target_status": "idle",
        "is_target_active": False,
        "isTargetActive": False,
        "target_pod_id": None,
        "targetPodId": None,
        "endpoint": None,
        "is_solved": False,
        "isSolved": False,
    },
    {
        "id": "ctf-02",
        "title": "Zero-Knowledge Math Leak",
        "category": "CRYPTO",
        "points": 300,
        "difficulty": "Medium",
        "description": "Reverse the modular exponentiation cipher with weak prime generators to uncover the session secret.",
        "flag": "ACE{ZK_DISCRETE_LOG_PWNED_89}",
        "solved_count": 6,
        "solvedCount": 6,
        "port": 9002,
        "docker_image": "eci-ctf-crypto-zk:latest",
        "target_status": "idle",
        "is_target_active": False,
        "isTargetActive": False,
        "target_pod_id": None,
        "targetPodId": None,
        "endpoint": None,
        "is_solved": False,
        "isSolved": False,
    },
    {
        "id": "ctf-03",
        "title": "K8s NetworkPolicy Pivot",
        "category": "WEB",
        "points": 500,
        "difficulty": "Hard",
        "description": "Bypass internal CoreDNS restrictions and extract tenant authorization tokens from the internal metadata daemon.",
        "flag": "ACE{COREDNS_METADATA_EXFIL_2026}",
        "solved_count": 2,
        "solvedCount": 2,
        "port": 8080,
        "docker_image": "eci-ctf-web-k8s:latest",
        "target_status": "idle",
        "is_target_active": False,
        "isTargetActive": False,
        "target_pod_id": None,
        "targetPodId": None,
        "endpoint": None,
        "is_solved": False,
        "isSolved": False,
    },
    {
        "id": "ctf-04",
        "title": "High-Concurrency Polyglot Sieve",
        "category": "ALGO",
        "points": 250,
        "difficulty": "Medium",
        "description": "Implement a sub-5ms prime factorizer across 10,000 queries in Go or C++ without triggering OOM limits.",
        "flag": "ACE{POLYGLOT_SIEVE_OOM_BYPASS}",
        "solved_count": 9,
        "solvedCount": 9,
        "port": 9004,
        "docker_image": "eci-ctf-algo-sieve:latest",
        "target_status": "idle",
        "is_target_active": False,
        "isTargetActive": False,
        "target_pod_id": None,
        "targetPodId": None,
        "endpoint": None,
        "is_solved": False,
        "isSolved": False,
    },
    {
        "id": "ctf-05",
        "title": "ELF Binary Stripped License Key",
        "category": "REVERSE",
        "points": 350,
        "difficulty": "Hard",
        "description": "Disassemble stripped 64-bit Linux ELF binary and reconstruct the rolling XOR key check algorithm.",
        "flag": "ACE{X86_64_STRIPPED_GHIDRA_HERO}",
        "solved_count": 4,
        "solvedCount": 4,
        "port": 9005,
        "docker_image": "eci-ctf-rev-elf:latest",
        "target_status": "idle",
        "is_target_active": False,
        "isTargetActive": False,
        "target_pod_id": None,
        "targetPodId": None,
        "endpoint": None,
        "is_solved": False,
        "isSolved": False,
    },
    {
        "id": "ctf-06",
        "title": "SQL Injection Blind Time Exfiltration",
        "category": "WEB",
        "points": 200,
        "difficulty": "Easy",
        "description": "Exfiltrate academic grade database secrets using time-delay boolean payloads against the vulnerable search filter.",
        "flag": "ACE{BLIND_SQLI_TIME_SLEEP_1337}",
        "solved_count": 18,
        "solvedCount": 18,
        "port": 8081,
        "docker_image": "eci-ctf-web-sqli:latest",
        "target_status": "idle",
        "is_target_active": False,
        "isTargetActive": False,
        "target_pod_id": None,
        "targetPodId": None,
        "endpoint": None,
        "is_solved": False,
        "isSolved": False,
    },
    {
        "id": "ctf-07",
        "title": "ROP Emporium: Ret2Win x86_64",
        "category": "PWN",
        "points": 400,
        "difficulty": "Hard",
        "description": "Construct an NX-bypassing Return-Oriented-Programming chain using pop rdi and ret gadgets.",
        "flag": "ACE{ROP_RET2WIN_GADGET_POP_RDI}",
        "solved_count": 3,
        "solvedCount": 3,
        "port": 9007,
        "docker_image": "eci-ctf-pwn-rop:latest",
        "target_status": "idle",
        "is_target_active": False,
        "isTargetActive": False,
        "target_pod_id": None,
        "targetPodId": None,
        "endpoint": None,
        "is_solved": False,
        "isSolved": False,
    },
    {
        "id": "ctf-08",
        "title": "Elliptic Curve Nonce Leakage Attack",
        "category": "CRYPTO",
        "points": 450,
        "difficulty": "Extreme",
        "description": "Exploit reused ECDSA nonce values across consecutive signature packets to recover the university private key.",
        "flag": "ACE{ECDSA_NONCE_REUSE_RECOVERED}",
        "solved_count": 1,
        "solvedCount": 1,
        "port": 9008,
        "docker_image": "eci-ctf-crypto-ecdsa:latest",
        "target_status": "idle",
        "is_target_active": False,
        "isTargetActive": False,
        "target_pod_id": None,
        "targetPodId": None,
        "endpoint": None,
        "is_solved": False,
        "isSolved": False,
    },
    {
        "id": "ctf-09",
        "title": "WASM Bytecode Custom Section Trap",
        "category": "REVERSE",
        "points": 300,
        "difficulty": "Medium",
        "description": "Analyze compiled WebAssembly (.wasm) AST and extract hidden flag payload stored in custom metadata section.",
        "flag": "ACE{WASM_SECTION_CUSTOM_EXTRACT}",
        "solved_count": 7,
        "solvedCount": 7,
        "port": 9009,
        "docker_image": "eci-ctf-rev-wasm:latest",
        "target_status": "idle",
        "is_target_active": False,
        "isTargetActive": False,
        "target_pod_id": None,
        "targetPodId": None,
        "endpoint": None,
        "is_solved": False,
        "isSolved": False,
    },
    {
        "id": "ctf-10",
        "title": "Cache-Oblivious Matrix Transposition",
        "category": "ALGO",
        "points": 200,
        "difficulty": "Easy",
        "description": "Design recursive divide-and-conquer matrix transposition that minimizes CPU cache misses across L1/L2/L3.",
        "flag": "ACE{CACHE_CONSCIOUS_SIMD_AVX2}",
        "solved_count": 15,
        "solvedCount": 15,
        "port": 9010,
        "docker_image": "eci-ctf-algo-matrix:latest",
        "target_status": "idle",
        "is_target_active": False,
        "isTargetActive": False,
        "target_pod_id": None,
        "targetPodId": None,
        "endpoint": None,
        "is_solved": False,
        "isSolved": False,
    }
]

# 7 Inter-University Leaderboard Teams
DEFAULT_SCOREBOARD = [
    {
        "id": "score-01",
        "rank": 1,
        "team_name": "ByteKnights",
        "university": "Dhaka University (DU)",
        "team": "ByteKnights (DU)",
        "points": 1450,
        "points_delta": 150,
        "solved_count": 7,
        "solved": 7,
        "total_challenges": 10,
        "trend": "same",
        "rank_shift": 0,
        "last_submission": "1m ago",
        "lastSubmission": "1m ago",
        "solved_categories": ["PWN", "WEB", "CRYPTO", "ALGO", "REVERSE"],
        "category_badges": [
            {"category": "PWN", "count": 2},
            {"category": "WEB", "count": 2},
            {"category": "CRYPTO", "count": 1},
            {"category": "ALGO", "count": 1},
            {"category": "REVERSE", "count": 1}
        ]
    },
    {
        "id": "score-02",
        "rank": 2,
        "team_name": "NullPointers",
        "university": "BUET",
        "team": "NullPointers (BUET)",
        "points": 1200,
        "points_delta": 300,
        "solved_count": 6,
        "solved": 6,
        "total_challenges": 10,
        "trend": "up",
        "rank_shift": 1,
        "last_submission": "3m ago",
        "lastSubmission": "3m ago",
        "solved_categories": ["PWN", "CRYPTO", "ALGO"],
        "category_badges": [
            {"category": "PWN", "count": 2},
            {"category": "CRYPTO", "count": 2},
            {"category": "ALGO", "count": 2}
        ]
    },
    {
        "id": "score-03",
        "rank": 3,
        "team_name": "ZeroTrust Warriors",
        "university": "North South University (NSU)",
        "team": "ZeroTrust Warriors (NSU)",
        "points": 950,
        "points_delta": 0,
        "solved_count": 5,
        "solved": 5,
        "total_challenges": 10,
        "trend": "down",
        "rank_shift": -1,
        "last_submission": "12m ago",
        "lastSubmission": "12m ago",
        "solved_categories": ["WEB", "ALGO", "REVERSE"],
        "category_badges": [
            {"category": "WEB", "count": 2},
            {"category": "ALGO", "count": 2},
            {"category": "REVERSE", "count": 1}
        ]
    },
    {
        "id": "score-04",
        "rank": 4,
        "team_name": "CodeCrushers",
        "university": "IUT",
        "team": "CodeCrushers (IUT)",
        "points": 700,
        "points_delta": 200,
        "solved_count": 4,
        "solved": 4,
        "total_challenges": 10,
        "trend": "same",
        "rank_shift": 0,
        "last_submission": "15m ago",
        "lastSubmission": "15m ago",
        "solved_categories": ["ALGO", "PWN"],
        "category_badges": [
            {"category": "ALGO", "count": 2},
            {"category": "PWN", "count": 2}
        ]
    },
    {
        "id": "score-05",
        "rank": 5,
        "team_name": "CyberHuskies",
        "university": "SUST",
        "team": "CyberHuskies (SUST)",
        "points": 550,
        "points_delta": 100,
        "solved_count": 3,
        "solved": 3,
        "total_challenges": 10,
        "trend": "same",
        "rank_shift": 0,
        "last_submission": "24m ago",
        "lastSubmission": "24m ago",
        "solved_categories": ["WEB", "CRYPTO"],
        "category_badges": [
            {"category": "WEB", "count": 2},
            {"category": "CRYPTO", "count": 1}
        ]
    },
    {
        "id": "score-06",
        "rank": 6,
        "team_name": "BinaryBandits",
        "university": "BRAC University (BRACU)",
        "team": "BinaryBandits (BRACU)",
        "points": 400,
        "points_delta": 150,
        "solved_count": 2,
        "solved": 2,
        "total_challenges": 10,
        "trend": "up",
        "rank_shift": 2,
        "last_submission": "31m ago",
        "lastSubmission": "31m ago",
        "solved_categories": ["PWN", "ALGO"],
        "category_badges": [
            {"category": "PWN", "count": 1},
            {"category": "ALGO", "count": 1}
        ]
    },
    {
        "id": "score-07",
        "rank": 7,
        "team_name": "StackSmashers",
        "university": "RUET",
        "team": "StackSmashers (RUET)",
        "points": 350,
        "points_delta": 0,
        "solved_count": 2,
        "solved": 2,
        "total_challenges": 10,
        "trend": "down",
        "rank_shift": -1,
        "last_submission": "45m ago",
        "lastSubmission": "45m ago",
        "solved_categories": ["PWN", "WEB"],
        "category_badges": [
            {"category": "PWN", "count": 1},
            {"category": "WEB", "count": 1}
        ]
    }
]


class LocalSupabaseClient:
    def __init__(self, db_path: str = DB_PATH):
        self.db_path = os.path.abspath(db_path)
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self._conn = None
        self._init_db()

    def get_connection(self) -> sqlite3.Connection:
        if self._conn is None:
            self._conn = sqlite3.connect(self.db_path, check_same_thread=False)
        return self._conn

    def table(self, table_name: str) -> LocalTableQuery:
        return LocalTableQuery(self, table_name)

    def _init_db(self):
        conn = self.get_connection()
        cursor = conn.cursor()

        tables = [
            "pod_catalog", "tenants", "users", "course_catalog", "semesters",
            "course_offerings", "enrollments", "assignments", "announcements",
            "submissions", "billing_transactions", "exams", "exam_questions",
            "exam_sessions", "exam_submissions", "course_modules", "course_resources",
            "tenant_enabled_pods", "ctf_challenges", "scoreboard", "ctf_deployments", "ctf_submissions",
            "audit_logs"
        ]
        for t in tables:
            cursor.execute(f"CREATE TABLE IF NOT EXISTS {t} (id TEXT PRIMARY KEY, data TEXT)")
        conn.commit()

        # Seed initial data if database is empty
        cursor.execute("SELECT COUNT(*) FROM tenants")
        if cursor.fetchone()[0] == 0:
            self._seed_default_data()

        # Self-healing migration checks for academic & arena content
        self._ensure_complete_seed_data(cursor)
        conn.commit()

    def _ensure_complete_seed_data(self, cursor: sqlite3.Cursor):
        """Self-healing checks: re-seed tables if empty or missing canonical records."""
        # 1. Assignments
        for asgn in DEFAULT_ASSIGNMENTS:
            cursor.execute("SELECT COUNT(*) FROM assignments WHERE id = ?", (asgn["id"],))
            if cursor.fetchone()[0] == 0:
                self.table("assignments").insert(asgn).execute()

        # 2. Course Modules
        for mod in DEFAULT_MODULES:
            cursor.execute("SELECT COUNT(*) FROM course_modules WHERE id = ?", (mod["id"],))
            if cursor.fetchone()[0] == 0:
                self.table("course_modules").insert(mod).execute()

        # 3. Course Resources
        for res in DEFAULT_RESOURCES:
            cursor.execute("SELECT COUNT(*) FROM course_resources WHERE id = ?", (res["id"],))
            if cursor.fetchone()[0] == 0:
                self.table("course_resources").insert(res).execute()

        # 4. Exams
        for ex in DEFAULT_EXAMS:
            cursor.execute("SELECT COUNT(*) FROM exams WHERE id = ?", (ex["id"],))
            if cursor.fetchone()[0] == 0:
                self.table("exams").insert(ex).execute()

        # 5. Exam Questions
        for q in DEFAULT_EXAM_QUESTIONS:
            cursor.execute("SELECT COUNT(*) FROM exam_questions WHERE id = ?", (q["id"],))
            if cursor.fetchone()[0] == 0:
                self.table("exam_questions").insert(q).execute()

        # 6. Submissions
        for sub in DEFAULT_SUBMISSIONS:
            cursor.execute("SELECT COUNT(*) FROM submissions WHERE id = ?", (sub["id"],))
            if cursor.fetchone()[0] == 0:
                self.table("submissions").insert(sub).execute()

        # 7. CTF Challenges
        for chal in DEFAULT_CHALLENGES:
            cursor.execute("SELECT COUNT(*) FROM ctf_challenges WHERE id = ?", (chal["id"],))
            if cursor.fetchone()[0] == 0:
                self.table("ctf_challenges").insert(chal).execute()

        # 8. Scoreboard
        for score in DEFAULT_SCOREBOARD:
            cursor.execute("SELECT COUNT(*) FROM scoreboard WHERE id = ?", (score["id"],))
            if cursor.fetchone()[0] == 0:
                self.table("scoreboard").insert(score).execute()

    def _seed_default_data(self):
        print(f"[*] Initializing local database with Academic seed data at: {self.db_path}")

        # 1. Tenant
        self.table("tenants").insert({
            "id": TENANT_ID,
            "name": "Polyglot University",
            "type": "university",
            "path": "university",
            "compute_credits": 10000.0,
            "subscription_tier": "Enterprise",
            "force_wasm": False
        }).execute()

        # 2. Pod Catalog
        pods = [
            {"id": "cpp-basic", "name": "C++ Sandbox", "docker_image": "eci-cpp-engine:latest", "language": "cpp", "base_cost": 1.0},
            {"id": "python-ds", "name": "Python Data Science", "docker_image": "eci-python-engine:latest", "language": "python", "base_cost": 1.5},
            {"id": "go-sys", "name": "Go 1.22", "docker_image": "eci-go-engine:latest", "language": "go", "base_cost": 1.0},
            {"id": "rust-sys", "name": "Rust Cargo", "docker_image": "eci-rust-engine:latest", "language": "rust", "base_cost": 1.2},
            {"id": "java-basic", "name": "Java 21 JVM", "docker_image": "eci-jvm-engine:latest", "language": "jvm", "base_cost": 1.2},
            {"id": "csharp-dotnet", "name": "C# .NET 8.0", "docker_image": "eci-dotnet-engine:latest", "language": "dotnet", "base_cost": 1.2},
            {"id": "node-js", "name": "Node.js Engine", "docker_image": "eci-node-engine:latest", "language": "javascript", "base_cost": 1.0},
            {"id": "wasm-cpp", "name": "C++ WASM", "docker_image": "eci-wasm-engine:latest", "language": "cpp", "base_cost": 1.0},
        ]
        for p in pods:
            self.table("pod_catalog").insert(p).execute()
            self.table("tenant_enabled_pods").insert({
                "id": str(uuid.uuid4()),
                "tenant_path": "university",
                "pod_id": p["id"]
            }).execute()

        # 3. Default Users
        def _hash(pw: str) -> str:
            return bcrypt.hashpw(pw.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

        users = [
            {
                "id": "11111111-1111-1111-1111-111111111111",
                "email": "admin@polyglot.edu",
                "display_name": "University Admin",
                "hashed_password": _hash("Admin123!"),
                "role": "admin",
                "tenant_id": TENANT_ID,
                "tenant_path": "university"
            },
            {
                "id": FACULTY_ID,
                "email": "faculty@polyglot.edu",
                "display_name": "Prof. Dr. Rahman",
                "hashed_password": _hash("Faculty123!"),
                "role": "faculty",
                "tenant_id": TENANT_ID,
                "tenant_path": "university"
            },
            {
                "id": STUDENT_KARIM_ID,
                "email": "student@polyglot.edu",
                "display_name": "Karim Ahmed",
                "hashed_password": _hash("Student123!"),
                "role": "student",
                "tenant_id": TENANT_ID,
                "tenant_path": "university"
            },
            {
                "id": STUDENT_ADNAN_ID,
                "email": "adnan03.uits@gmail.com",
                "display_name": "Adnan",
                "hashed_password": _hash("Student123!"),
                "role": "student",
                "tenant_id": TENANT_ID,
                "tenant_path": "university"
            }
        ]
        for u in users:
            self.table("users").insert(u).execute()

        # 4. Semesters
        sem_fall = {
            "id": "44444444-4444-4444-4444-444444444444",
            "tenant_id": TENANT_ID,
            "name": "Fall 2026",
            "start_date": "2026-08-15",
            "end_date": "2026-12-20"
        }
        sem_spring = {
            "id": "55555555-5555-5555-5555-555555555555",
            "tenant_id": TENANT_ID,
            "name": "Spring 2026",
            "start_date": "2026-01-10",
            "end_date": "2026-05-30"
        }
        self.table("semesters").insert([sem_fall, sem_spring]).execute()

        # 5. Course Catalog
        cat_4101 = {
            "id": "66666666-6666-6666-6666-666666666666",
            "tenant_id": TENANT_ID,
            "code": "CSE 4101",
            "title": "Distributed Systems & Microservices",
            "description": "Consensus protocols, gRPC, RPCs, Raft, zero-trust container orchestration.",
            "credits": 4
        }
        cat_3205 = {
            "id": "77777777-7777-7777-7777-777777777777",
            "tenant_id": TENANT_ID,
            "code": "CSE 3205",
            "title": "Operating Systems & Kernels",
            "description": "Process scheduling, virtual memory, paging, POSIX system calls.",
            "credits": 3
        }
        cat_5302 = {
            "id": "88888888-8888-8888-8888-888888888888",
            "tenant_id": TENANT_ID,
            "code": "SEC 5302",
            "title": "Offensive Security & CTF Arena",
            "description": "Binary exploitation, reverse engineering, stack smashes, ROP chains.",
            "credits": 4
        }
        self.table("course_catalog").insert([cat_4101, cat_3205, cat_5302]).execute()

        # 6. Course Offerings
        offering_1 = {
            "id": OFFERING_4101_ID,
            "course_catalog_id": cat_4101["id"],
            "semester_id": sem_fall["id"],
            "tenant_id": TENANT_ID,
            "faculty_id": FACULTY_ID,
            "section_number": "Section 01",
            "max_capacity": 50
        }
        offering_2 = {
            "id": OFFERING_3205_ID,
            "course_catalog_id": cat_3205["id"],
            "semester_id": sem_fall["id"],
            "tenant_id": TENANT_ID,
            "faculty_id": FACULTY_ID,
            "section_number": "Section 02",
            "max_capacity": 40
        }
        self.table("course_offerings").insert([offering_1, offering_2]).execute()

        # 7. Enrollments
        self.table("enrollments").insert([
            {
                "id": str(uuid.uuid4()),
                "student_id": STUDENT_KARIM_ID,
                "course_offering_id": OFFERING_4101_ID,
                "status": "active"
            },
            {
                "id": str(uuid.uuid4()),
                "student_id": STUDENT_KARIM_ID,
                "course_offering_id": OFFERING_3205_ID,
                "status": "active"
            },
            {
                "id": str(uuid.uuid4()),
                "student_id": STUDENT_ADNAN_ID,
                "course_offering_id": OFFERING_4101_ID,
                "status": "active"
            },
            {
                "id": str(uuid.uuid4()),
                "student_id": STUDENT_ADNAN_ID,
                "course_offering_id": OFFERING_3205_ID,
                "status": "active"
            }
        ]).execute()

        # 8. Announcements
        self.table("announcements").insert({
            "id": str(uuid.uuid4()),
            "course_offering_id": OFFERING_4101_ID,
            "faculty_id": FACULTY_ID,
            "title": "Welcome to CSE 4101: Distributed Systems & Microservices",
            "body": "Welcome everyone! Labs will be held inside the zero-trust VS Code workspace. Check the syllabus and ensure you can launch your pods."
        }).execute()

        print("[+] Academic database successfully initialized and seeded with demo classes, teachers, and students.")
