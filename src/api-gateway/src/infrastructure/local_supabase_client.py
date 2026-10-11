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

            # Ordering
            for col, desc in self._orders:
                filtered.sort(key=lambda x: str(x.get(col) or ""), reverse=desc)

            total_count = len(filtered)
            if self._limit is not None:
                filtered = filtered[:self._limit]

            return QueryResponse(filtered, total_count if self._count else len(filtered))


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
            "tenant_enabled_pods"
        ]
        for t in tables:
            cursor.execute(f"CREATE TABLE IF NOT EXISTS {t} (id TEXT PRIMARY KEY, data TEXT)")
        conn.commit()

        # Seed initial data if database is empty
        cursor.execute("SELECT COUNT(*) FROM tenants")
        if cursor.fetchone()[0] == 0:
            self._seed_default_data()

    def _seed_default_data(self):
        print(f"[*] Initializing local database with Academic seed data at: {self.db_path}")

        # 1. Tenant
        tenant_id = "12345678-1234-5678-1234-567812345678"
        self.table("tenants").insert({
            "id": tenant_id,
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
                "tenant_id": tenant_id,
                "tenant_path": "university"
            },
            {
                "id": "22222222-2222-2222-2222-222222222222",
                "email": "faculty@polyglot.edu",
                "display_name": "Prof. Dr. Rahman",
                "hashed_password": _hash("Faculty123!"),
                "role": "faculty",
                "tenant_id": tenant_id,
                "tenant_path": "university"
            },
            {
                "id": "33333333-3333-3333-3333-333333333333",
                "email": "student@polyglot.edu",
                "display_name": "Karim Ahmed",
                "hashed_password": _hash("Student123!"),
                "role": "student",
                "tenant_id": tenant_id,
                "tenant_path": "university"
            }
        ]
        for u in users:
            self.table("users").insert(u).execute()

        # 4. Semesters
        sem_fall = {
            "id": "44444444-4444-4444-4444-444444444444",
            "tenant_id": tenant_id,
            "name": "Fall 2026",
            "start_date": "2026-08-15",
            "end_date": "2026-12-20"
        }
        sem_spring = {
            "id": "55555555-5555-5555-5555-555555555555",
            "tenant_id": tenant_id,
            "name": "Spring 2026",
            "start_date": "2026-01-10",
            "end_date": "2026-05-30"
        }
        self.table("semesters").insert([sem_fall, sem_spring]).execute()

        # 5. Course Catalog
        cat_4101 = {
            "id": "66666666-6666-6666-6666-666666666666",
            "tenant_id": tenant_id,
            "code": "CSE 4101",
            "title": "Distributed Systems & Microservices",
            "description": "Consensus protocols, gRPC, RPCs, Raft, zero-trust container orchestration.",
            "credits": 4
        }
        cat_3205 = {
            "id": "77777777-7777-7777-7777-777777777777",
            "tenant_id": tenant_id,
            "code": "CSE 3205",
            "title": "Operating Systems & Kernels",
            "description": "Process scheduling, virtual memory, paging, POSIX system calls.",
            "credits": 3
        }
        cat_5302 = {
            "id": "88888888-8888-8888-8888-888888888888",
            "tenant_id": tenant_id,
            "code": "SEC 5302",
            "title": "Offensive Security & CTF Arena",
            "description": "Binary exploitation, reverse engineering, stack smashes, ROP chains.",
            "credits": 4
        }
        self.table("course_catalog").insert([cat_4101, cat_3205, cat_5302]).execute()

        # 6. Course Offerings
        offering_1 = {
            "id": "aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa",
            "course_catalog_id": cat_4101["id"],
            "semester_id": sem_fall["id"],
            "tenant_id": tenant_id,
            "faculty_id": users[1]["id"],
            "section_number": "Section 01",
            "max_capacity": 50
        }
        offering_2 = {
            "id": "bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb",
            "course_catalog_id": cat_3205["id"],
            "semester_id": sem_fall["id"],
            "tenant_id": tenant_id,
            "faculty_id": users[1]["id"],
            "section_number": "Section 02",
            "max_capacity": 40
        }
        self.table("course_offerings").insert([offering_1, offering_2]).execute()

        # 7. Enrollments
        self.table("enrollments").insert([
            {
                "id": str(uuid.uuid4()),
                "student_id": users[2]["id"],
                "course_offering_id": offering_1["id"],
                "status": "active"
            },
            {
                "id": str(uuid.uuid4()),
                "student_id": users[2]["id"],
                "course_offering_id": offering_2["id"],
                "status": "active"
            }
        ]).execute()

        # 8. Sample Assignments
        self.table("assignments").insert([
            {
                "id": str(uuid.uuid4()),
                "course_offering_id": offering_1["id"],
                "created_by_faculty_id": users[1]["id"],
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
                "id": str(uuid.uuid4()),
                "course_offering_id": offering_1["id"],
                "created_by_faculty_id": users[1]["id"],
                "title": "Quiz 02: gRPC Serialization",
                "description": "Protocol buffer serialization benchmark across polyglot workers.",
                "max_marks": 50.0,
                "due_date": "2026-10-30T23:59:59Z",
                "status": "published"
            }
        ]).execute()

        # 9. Announcements
        self.table("announcements").insert({
            "id": str(uuid.uuid4()),
            "course_offering_id": offering_1["id"],
            "faculty_id": users[1]["id"],
            "title": "Welcome to CSE 4101: Distributed Systems & Microservices",
            "body": "Welcome everyone! Labs will be held inside the zero-trust VS Code workspace. Check the syllabus and ensure you can launch your pods."
        }).execute()

        print("[+] Academic database successfully initialized and seeded with demo classes, teachers, and students.")
