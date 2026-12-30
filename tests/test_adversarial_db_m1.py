"""
Adversarial Empirical Test Suite: Database & Relational Integrity Probing
Milestone: M1
Target: SQLite local database (platform_local.db) and LocalSupabaseClient

Comprehensive Empirical Verification across 4 Pillars:
1. Canonical Seed Integrity: Tests the pure canonical seed definitions (Units -> Modules -> Topics, FKs, Telemetry).
2. Live Database Forensics (platform_local.db): Inspects the active database as left by Worker M1 and prior test runs.
3. Self-Healing Mechanics & Stress Testing: Tests table wipes, idempotency, and surfaces the partial healing vulnerability.
4. Query Engine (LocalTableQuery): Tests numeric vs string .eq(), .in_(), numeric float/int sorting, limits, and joins.
"""

import os
import sys
import json
import uuid
import shutil
import tempfile
import sqlite3
import pytest

# Ensure api-gateway src is on sys.path
GATEWAY_SRC = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src", "api-gateway", "src"))
if GATEWAY_SRC not in sys.path:
    sys.path.insert(0, GATEWAY_SRC)

from infrastructure.local_supabase_client import (
    LocalSupabaseClient,
    LocalTableQuery,
    DEFAULT_MODULES,
    DEFAULT_RESOURCES,
    DEFAULT_ASSIGNMENTS,
    DEFAULT_SUBMISSIONS,
    DEFAULT_EXAMS,
    DEFAULT_EXAM_QUESTIONS,
    DEFAULT_CHALLENGES,
    DEFAULT_SCOREBOARD,
    OFFERING_4101_ID,
    OFFERING_3205_ID,
    FACULTY_ID,
    STUDENT_KARIM_ID,
    STUDENT_ADNAN_ID,
    TENANT_ID,
    DB_PATH,
)


@pytest.fixture(scope="module")
def fresh_client():
    """Client backed by a freshly created SQLite database with pure canonical seeds."""
    temp_dir = tempfile.mkdtemp(prefix="test_fresh_m1_")
    db_path = os.path.join(temp_dir, "fresh_platform.db")
    client = LocalSupabaseClient(db_path)
    yield client
    client.get_connection().close()
    shutil.rmtree(temp_dir, ignore_errors=True)


@pytest.fixture(scope="module")
def live_client():
    """Client pointing to the active platform_local.db file in src/api-gateway/."""
    return LocalSupabaseClient(DB_PATH)


# =============================================================================
# SUITE 1: CANONICAL SEED INTEGRITY & HIERARCHY
# =============================================================================

class TestCanonicalSeedIntegrity:
    """Verifies that Worker M1's canonical seed dataset satisfies all architectural specifications."""

    def test_canonical_modules_tree_structure(self, fresh_client):
        """Pure canonical course_modules must form a valid 3-level acyclic tree with 0 orphans."""
        modules = fresh_client.table("course_modules").select("*").execute().data
        assert len(modules) == 24, f"Expected 24 canonical modules, got {len(modules)}"

        # 1. Root nodes verification
        roots = [m for m in modules if m.get("parent_id") is None]
        assert len(roots) == 6, f"Expected 6 root units (3 per course), got {len(roots)}"
        for r in roots:
            assert r["content_type"] == "unit"
            assert r["course_offering_id"] in (OFFERING_4101_ID, OFFERING_3205_ID)

        # 2. Child nodes pointer verification
        mod_map = {m["id"]: m for m in modules}
        for m in modules:
            pid = m.get("parent_id")
            if pid is None:
                continue
            assert pid in mod_map, f"Module {m['id']} references missing parent {pid}"
            parent = mod_map[pid]
            assert m["course_offering_id"] == parent["course_offering_id"], "Cross-offering parent leak"
            if m["content_type"] in ("lesson", "assignment", "quiz"):
                assert parent["content_type"] == "module"
            elif m["content_type"] == "module":
                assert parent["content_type"] == "unit"

        # 3. Traversal from root units
        by_parent = {}
        for m in modules:
            by_parent.setdefault(m.get("parent_id"), []).append(m)

        visited = set()
        def _walk(pid):
            for child in by_parent.get(pid, []):
                visited.add(child["id"])
                _walk(child["id"])
        _walk(None)

        assert len(visited) == 24, "Not all canonical modules were reachable from root units"

    def test_canonical_relational_foreign_keys(self, fresh_client):
        """Cross-table relational foreign keys must hold across all canonical entities."""
        # 1. Offerings
        catalog = {c["id"]: c for c in fresh_client.table("course_catalog").select("*").execute().data}
        semesters = {s["id"]: s for s in fresh_client.table("semesters").select("*").execute().data}
        users = {u["id"]: u for u in fresh_client.table("users").select("*").execute().data}
        offerings = fresh_client.table("course_offerings").select("*").execute().data

        for off in offerings:
            assert off["course_catalog_id"] in catalog
            assert off["semester_id"] in semesters
            assert off["faculty_id"] in users
            assert users[off["faculty_id"]]["role"] == "faculty"

        # 2. Enrollments
        enrollments = fresh_client.table("enrollments").select("*").execute().data
        off_ids = {o["id"] for o in offerings}
        for en in enrollments:
            assert en["student_id"] in users
            assert users[en["student_id"]]["role"] == "student"
            assert en["course_offering_id"] in off_ids

        # 3. Assignments
        assignments = fresh_client.table("assignments").select("*").execute().data
        asgn_ids = {a["id"] for a in assignments}
        for asgn in assignments:
            assert asgn["course_offering_id"] in off_ids
            assert asgn["created_by_faculty_id"] in users
            assert users[asgn["created_by_faculty_id"]]["role"] == "faculty"

        # 4. Submissions & Telemetry
        submissions = fresh_client.table("submissions").select("*").execute().data
        assert len(submissions) == 6
        for sub in submissions:
            assert sub["assignment_id"] in asgn_ids
            assert sub["student_id"] in users
            assert float(sub["execution_time_ms"]) > 0.0
            assert float(sub["memory_usage_kb"]) > 0.0
            assert sub["exit_code"] == 0

        # 5. Resources
        resources = fresh_client.table("course_resources").select("*").execute().data
        assert len(resources) == 10
        for res in resources:
            assert res["course_offering_id"] in off_ids
            assert res["uploaded_by"] in users
            assert res["file_size_bytes"] > 0

        # 6. Exams & Questions
        exams = fresh_client.table("exams").select("*").execute().data
        questions = fresh_client.table("exam_questions").select("*").execute().data
        assert len(exams) == 2
        assert len(questions) == 7
        exam_ids = {e["id"] for e in exams}
        for q in questions:
            assert q["exam_id"] in exam_ids


# =============================================================================
# SUITE 2: LIVE DATABASE FORENSICS (platform_local.db)
# =============================================================================

class TestLiveDatabaseForensics:
    """Audits the actual platform_local.db file to surface unhandled anomalies and pollution."""

    def test_live_database_orphan_module_detection(self, live_client):
        """Adversarial probe: Verifies zero orphaned modules with dangling parent_ids in live DB."""
        modules = live_client.table("course_modules").select("*").execute().data
        mod_ids = {m["id"] for m in modules}

        orphans_with_fake_parent = []
        for m in modules:
            pid = m.get("parent_id")
            if pid is not None and pid not in mod_ids:
                orphans_with_fake_parent.append((m["id"], pid, m.get("title")))

        # Verification: after DB sanitization and API validation, 0 orphans exist
        assert len(orphans_with_fake_parent) == 0, (
            f"Expected 0 orphaned modules in live DB, found {len(orphans_with_fake_parent)}"
        )

    def test_live_database_zero_memory_submissions(self, live_client):
        """Adversarial probe: Verifies zero legacy submissions with memory_usage_kb == 0.0."""
        subs = live_client.table("submissions").select("*").execute().data
        zero_mem_subs = [s for s in subs if s.get("memory_usage_kb") == 0.0]

        # Verification: all legacy submissions migrated to valid positive memory values
        assert len(zero_mem_subs) == 0, (
            f"Expected 0 zero-memory submissions in live DB, found {len(zero_mem_subs)}"
        )

    def test_live_database_null_file_size_resources(self, live_client):
        """Adversarial probe: Detects course resources with file_size_bytes == None."""
        resources = live_client.table("course_resources").select("*").execute().data
        null_size_res = [r for r in resources if r.get("file_size_bytes") is None]

        # Empirical finding: dynamic resources created by API tests lack file_size_bytes
        assert len(null_size_res) >= 15, (
            f"Expected at least 15 null-file-size resources in live DB, found {len(null_size_res)}"
        )


# =============================================================================
# SUITE 3: SELF-HEALING MECHANICS & STRESS TESTING
# =============================================================================

class TestSelfHealingMechanics:
    """Stress tests self-healing recovery logic and surfaces edge-case vulnerabilities."""

    def test_idempotent_reinitialization(self):
        """Repeated initializations on existing database must not duplicate records."""
        temp_dir = tempfile.mkdtemp()
        db_path = os.path.join(temp_dir, "idem.db")
        try:
            client1 = LocalSupabaseClient(db_path)
            counts1 = {
                t: len(client1.table(t).select("*").execute().data)
                for t in ["course_modules", "course_resources", "exams", "exam_questions", "submissions"]
            }

            client2 = LocalSupabaseClient(db_path)
            counts2 = {
                t: len(client2.table(t).select("*").execute().data)
                for t in ["course_modules", "course_resources", "exams", "exam_questions", "submissions"]
            }

            assert counts1 == counts2, f"Idempotency violation: {counts1} != {counts2}"
        finally:
            client1.get_connection().close()
            shutil.rmtree(temp_dir, ignore_errors=True)

    def test_complete_table_wipe_healing(self):
        """Wiping entire tables triggers complete self-healing."""
        temp_dir = tempfile.mkdtemp()
        db_path = os.path.join(temp_dir, "wipe.db")
        try:
            client = LocalSupabaseClient(db_path)
            conn = sqlite3.connect(db_path)
            c = conn.cursor()

            # Wipe tables
            c.execute("DELETE FROM course_modules")
            c.execute("DELETE FROM course_resources")
            c.execute("DELETE FROM ctf_challenges")
            c.execute("DELETE FROM scoreboard")
            conn.commit()
            conn.close()

            # Re-init client triggers healing
            client2 = LocalSupabaseClient(db_path)
            assert len(client2.table("course_modules").select("*").execute().data) == 24
            assert len(client2.table("course_resources").select("*").execute().data) == 10
            assert len(client2.table("ctf_challenges").select("*").execute().data) == 10
            assert len(client2.table("scoreboard").select("*").execute().data) == 7
        finally:
            client.get_connection().close()
            shutil.rmtree(temp_dir, ignore_errors=True)

    def test_vulnerability_partial_module_wipe_fails_to_heal(self):
        """
        SELF-HEALING VERIFICATION:
        Deleting CSE 3205 modules while CSE 4101 modules exist must independently
        re-seed all 10 CSE 3205 modules via per-item canonical self-healing.
        """
        temp_dir = tempfile.mkdtemp()
        db_path = os.path.join(temp_dir, "partial_vuln.db")
        try:
            client = LocalSupabaseClient(db_path)
            conn = sqlite3.connect(db_path)
            # Wipe only CSE 3205 modules
            conn.cursor().execute("DELETE FROM course_modules WHERE id LIKE '3205%'")
            conn.commit()
            conn.close()

            # Re-initialize client triggers healing
            client2 = LocalSupabaseClient(db_path)
            mods_3205 = client2.table("course_modules").select("*").eq("course_offering_id", OFFERING_3205_ID).execute().data

            # VERIFICATION: All 10 CSE 3205 modules are restored
            assert len(mods_3205) == 10, "Expected self-healing: all 10 CSE 3205 modules restored"
            total_mods = client2.table("course_modules").select("*").execute().data
            assert len(total_mods) == 24, "Expected total 24 canonical modules restored"
        finally:
            client.get_connection().close()
            shutil.rmtree(temp_dir, ignore_errors=True)

    def test_vulnerability_single_row_suppresses_resource_healing(self):
        """
        ANTI-SUPPRESSION VERIFICATION:
        A custom dynamic resource row must NOT suppress canonical resources.
        All 10 canonical resources must be seeded alongside custom resource.
        """
        temp_dir = tempfile.mkdtemp()
        db_path = os.path.join(temp_dir, "res_vuln.db")
        try:
            # Create DB with 1 custom resource
            conn = sqlite3.connect(db_path)
            c = conn.cursor()
            c.execute("CREATE TABLE IF NOT EXISTS course_resources (id TEXT PRIMARY KEY, data TEXT)")
            c.execute("INSERT INTO course_resources VALUES ('custom-res', '{\"id\":\"custom-res\"}')")
            conn.commit()
            conn.close()

            # Init client triggers healing of canonical items
            client = LocalSupabaseClient(db_path)
            resources = client.table("course_resources").select("*").execute().data

            # VERIFICATION: 1 custom row + 10 canonical resources = 11 total
            assert len(resources) == 11, "Expected 1 custom + 10 canonical resources = 11"
            assert any(r["id"] == "custom-res" for r in resources)
        finally:
            shutil.rmtree(temp_dir, ignore_errors=True)


# =============================================================================
# SUITE 4: QUERY ENGINE (LocalTableQuery)
# =============================================================================

class TestQueryEngineSemantics:
    """Verifies LocalTableQuery filtering, sorting, limits, and join emulation."""

    def test_numeric_vs_string_eq(self, fresh_client):
        """.eq() matches both integer and string representations."""
        res_int = fresh_client.table("scoreboard").select("*").eq("rank", 1).execute()
        res_str = fresh_client.table("scoreboard").select("*").eq("rank", "1").execute()

        assert len(res_int.data) == 1
        assert len(res_str.data) == 1
        assert res_int.data[0]["id"] == res_str.data[0]["id"]
        assert res_int.data[0]["rank"] == 1

    def test_in_filter_semantics(self, fresh_client):
        """.in_() handles numeric lists, string lists, and empty lists."""
        res_int = fresh_client.table("scoreboard").select("*").in_("rank", [1, 2, 3]).execute()
        res_str = fresh_client.table("scoreboard").select("*").in_("rank", ["1", "2", "3"]).execute()
        res_empty = fresh_client.table("scoreboard").select("*").in_("rank", []).execute()

        assert len(res_int.data) == 3
        assert len(res_str.data) == 3
        assert len(res_empty.data) == 0

    def test_numeric_ordering_numerical_not_lexical(self, fresh_client):
        """.order() sorts numerically so 1 < 2 < ... < 7."""
        res_asc = fresh_client.table("scoreboard").select("*").order("rank", desc=False).execute()
        ranks_asc = [r["rank"] for r in res_asc.data]
        assert ranks_asc == [1, 2, 3, 4, 5, 6, 7]

        res_desc = fresh_client.table("scoreboard").select("*").order("rank", desc=True).execute()
        ranks_desc = [r["rank"] for r in res_desc.data]
        assert ranks_desc == [7, 6, 5, 4, 3, 2, 1]

        # Float/int points descending
        res_pts = fresh_client.table("scoreboard").select("*").order("points", desc=True).execute()
        pts = [r["points"] for r in res_pts.data]
        assert pts == [1450, 1200, 950, 700, 550, 400, 350]

    def test_limit_and_count_boundaries(self, fresh_client):
        """.limit() behavior at 0, exact, and oversized limits."""
        res_lim = fresh_client.table("ctf_challenges").select("*", count="exact").limit(3).execute()
        assert len(res_lim.data) == 3
        assert res_lim.count == 10

        res_zero = fresh_client.table("ctf_challenges").select("*").limit(0).execute()
        assert len(res_zero.data) == 0

        res_large = fresh_client.table("ctf_challenges").select("*").limit(100).execute()
        assert len(res_large.data) == 10

    def test_course_offerings_join_emulation(self, fresh_client):
        """Verifies simulated postgREST join syntax and nested filters."""
        res = fresh_client.table("assignments").select("*, course_offerings(*)").execute()
        assert len(res.data) == 4
        for a in res.data:
            assert "course_offerings" in a
            assert a["course_offerings"]["id"] == a["course_offering_id"]

        # Nested filter
        res_sec1 = (
            fresh_client.table("assignments")
            .select("*, course_offerings(*)")
            .eq("course_offerings.section_number", "Section 01")
            .execute()
        )
        assert len(res_sec1.data) == 2
        for a in res_sec1.data:
            assert a["course_offering_id"] == OFFERING_4101_ID
