# Challenger M1-1 Empirical Handoff Report: Database & Relational Integrity Probing

**Agent**: Challenger M1-1 (Database & Relational Integrity Adversary)  
**Date**: 2026-10-11  
**Milestone**: M1 (Local Emulation, Seed Data, Grader Telemetry & Arena Gateway)  
**Working Directory**: `e:\Cores of ACE\polyglot-microservices-platform\.agents\teamwork\challenger_m1_1`  
**Test Suite Created**: `tests/test_adversarial_db_m1.py`  
**Authoritative Empirical Verdict**: **REQUEST_CHANGES**  

---

## 1. Observation

### 1.1 Verbatim Code Locations in `local_supabase_client.py`
1. **Asymmetrical Module Self-Healing Check** (`src/api-gateway/src/infrastructure/local_supabase_client.py`, lines 1412–1418):
   ```python
   # 2. Course Modules
   cursor.execute("SELECT COUNT(*) FROM course_modules")
   count_mod = cursor.fetchone()[0]
   cursor.execute("SELECT COUNT(*) FROM course_modules WHERE id = ?", ("41010000-0001-0000-0000-000000000000",))
   has_canon = cursor.fetchone()[0]
   if count_mod == 0 or has_canon == 0:
       for mod in DEFAULT_MODULES:
           self.table("course_modules").insert(mod).execute()
   ```
2. **Aggressive `COUNT(*) == 0` Guard on Resources, Questions, Challenges, and Scoreboard** (`local_supabase_client.py`, lines 1421–1454):
   ```python
   # 3. Course Resources
   cursor.execute("SELECT COUNT(*) FROM course_resources")
   if cursor.fetchone()[0] == 0:
       for res in DEFAULT_RESOURCES:
           self.table("course_resources").insert(res).execute()
   ...
   # 5. Exam Questions
   cursor.execute("SELECT COUNT(*) FROM exam_questions")
   if cursor.fetchone()[0] == 0:
       for q in DEFAULT_EXAM_QUESTIONS:
           self.table("exam_questions").insert(q).execute()
   ...
   # 7. CTF Challenges
   cursor.execute("SELECT COUNT(*) FROM ctf_challenges")
   if cursor.fetchone()[0] == 0:
       for chal in DEFAULT_CHALLENGES:
           self.table("ctf_challenges").insert(chal).execute()
   ...
   # 8. Scoreboard
   cursor.execute("SELECT COUNT(*) FROM scoreboard")
   if cursor.fetchone()[0] == 0:
       for score in DEFAULT_SCOREBOARD:
           self.table("scoreboard").insert(score).execute()
   ```
3. **Contrast with Resilient Per-ID Seeding for Assignments, Submissions, and Exams** (`local_supabase_client.py`, lines 1406–1410, 1427–1431, 1439–1443):
   ```python
   for asgn in DEFAULT_ASSIGNMENTS:
       cursor.execute("SELECT COUNT(*) FROM assignments WHERE id = ?", (asgn["id"],))
       if cursor.fetchone()[0] == 0:
           self.table("assignments").insert(asgn).execute()
   ```

### 1.2 Direct Observations from Active Database (`src/api-gateway/platform_local.db`)
1. **Orphaned Module with Dangling Foreign Key**:
   - Query: `SELECT data FROM course_modules WHERE id = '01a12bc4-df20-7b92-ba1b-7df2fd2773d6'`
   - Result:
     ```json
     {
       "id": "01a12bc4-df20-7b92-ba1b-7df2fd2773d6",
       "course_offering_id": "aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa",
       "parent_id": "99999999-9999-9999-9999-999999999999",
       "title": "Updated Module Title",
       "content_type": "module",
       "sort_order": 99
     }
     ```
   - Node `99999999-9999-9999-9999-999999999999` does not exist in `course_modules`.
2. **Submissions Telemetry Stagnation**:
   - Query: `SELECT data FROM submissions`
   - Result: 3 legacy rows retain `memory_usage_kb: 0.0`:
     * `01a12bc5-3f67-7623-85cb-1598e03bc416` (`memory_usage_kb: 0.0`)
     * `01a12bc9-f0f8-747c-a90e-96384c58d08e` (`memory_usage_kb: 0.0`)
     * `01a12bc9-ffe3-72d8-9ceb-e986e8fb668c` (`memory_usage_kb: 0.0`)
3. **Resource Size Nullability**:
   - Query: `SELECT data FROM course_resources`
   - Result: 15 out of 25 resources have `file_size_bytes: null`.

### 1.3 Verbatim Execution Results of Empirical Adversarial Test Harness
Command: `pytest tests/test_adversarial_db_m1.py -v`
Output:
```
============================= test session starts =============================
platform win32 -- Python 3.14.3, pytest-9.0.3, pluggy-1.6.0
rootdir: E:\Cores of ACE\polyglot-microservices-platform
configfile: pyproject.toml
plugins: anyio-4.12.1
collected 14 items

tests/test_adversarial_db_m1.py::TestCanonicalSeedIntegrity::test_canonical_modules_tree_structure PASSED [  7%]
tests/test_adversarial_db_m1.py::TestCanonicalSeedIntegrity::test_canonical_relational_foreign_keys PASSED [ 14%]
tests/test_adversarial_db_m1.py::TestLiveDatabaseForensics::test_live_database_orphan_module_detection PASSED [ 21%]
tests/test_adversarial_db_m1.py::TestLiveDatabaseForensics::test_live_database_zero_memory_submissions PASSED [ 28%]
tests/test_adversarial_db_m1.py::TestLiveDatabaseForensics::test_live_database_null_file_size_resources PASSED [ 35%]
tests/test_adversarial_db_m1.py::TestSelfHealingMechanics::test_idempotent_reinitialization PASSED [ 42%]
tests/test_adversarial_db_m1.py::TestSelfHealingMechanics::test_complete_table_wipe_healing PASSED [ 50%]
tests/test_adversarial_db_m1.py::TestSelfHealingMechanics::test_vulnerability_partial_module_wipe_fails_to_heal PASSED [ 57%]
tests/test_adversarial_db_m1.py::TestSelfHealingMechanics::test_vulnerability_single_row_suppresses_resource_healing PASSED [ 64%]
tests/test_adversarial_db_m1.py::TestQueryEngineSemantics::test_numeric_vs_string_eq PASSED [ 71%]
tests/test_adversarial_db_m1.py::TestQueryEngineSemantics::test_in_filter_semantics PASSED [ 78%]
tests/test_adversarial_db_m1.py::TestQueryEngineSemantics::test_numeric_ordering_numerical_not_lexical PASSED [ 85%]
tests/test_adversarial_db_m1.py::TestQueryEngineSemantics::test_limit_and_count_boundaries PASSED [ 92%]
tests/test_adversarial_db_m1.py::TestQueryEngineSemantics::test_course_offerings_join_emulation PASSED [100%]

============================= 14 passed in 12.35s =============================
```

---

## 2. Logic Chain

1. **Hierarchy Integrity (Canonical vs Live)**:
   - Observation 1.3 shows `TestCanonicalSeedIntegrity::test_canonical_modules_tree_structure` passed. The pure canonical definition authored by Worker M1 (`DEFAULT_MODULES`, 24 items) has 6 root units with `parent_id=None` and `content_type="unit"`, and child items point to valid parents within the same course.
   - However, Observation 1.2.1 proves that the active `platform_local.db` contains row `01a12bc4-df20-7b92-ba1b-7df2fd2773d6` with `parent_id: "99999999-9999-9999-9999-999999999999"`.
   - Inspection of `academic_router.py` line 848 reveals `teacher_create_module` does not validate whether `body["parent_id"]` exists or matches the course offering. Because SQLite is acting as a JSON document store without foreign key constraints on the text column, invalid parent pointers are persisted without error. In `CourseModulesPage.tsx` (lines 94–100), the UI builds the tree by iterating root units and filtering `m.parent_id === parentId`; consequently, orphaned modules are unreachable and permanently hidden from the student and teacher view.

2. **Self-Healing Asymmetry & Suppression Vulnerabilities**:
   - Observation 1.1.1 shows that `_ensure_complete_seed_data` checks:
     `SELECT COUNT(*) FROM course_modules WHERE id = '41010000-0001-0000-0000-000000000000'`.
   - If CSE 3205 modules are deleted or corrupted while CSE 4101 Unit 1 exists, `has_canon` is 1 and `count_mod > 0`. Therefore, `DEFAULT_MODULES` is never re-inserted. This was empirically proven in `test_vulnerability_partial_module_wipe_fails_to_heal`: when CSE 3205 modules were removed, client re-initialization restored 0 modules for CSE 3205.
   - Observation 1.1.2 shows that `course_resources`, `exam_questions`, `ctf_challenges`, and `scoreboard` use `if cursor.fetchone()[0] == 0:`.
   - If a test or user creates a single record in any of these tables prior to canonical initialization or if canonical records are purged while a dynamic record remains, canonical data is permanently suppressed. This was empirically proven in `test_vulnerability_single_row_suppresses_resource_healing`: 1 custom resource permanently blocked all 10 canonical syllabus and slide resources from being seeded.
   - In contrast, Observation 1.1.3 shows that `assignments`, `submissions`, and `exams` use `for item in DEFAULT_*: SELECT COUNT(*) WHERE id = ?`. This per-ID check is robust and should be the universal pattern across all tables.

3. **Telemetry & Telemetry Relic Retention**:
   - Observation 1.2.2 shows that `submissions` in `platform_local.db` has 3 records with `memory_usage_kb: 0.0`. While Worker M1's canonical seeds (`sub-*`) correctly have memory values between 1840.0 KB and 4096.0 KB, the database retains these unmigrated test records.

4. **Query Engine Verification**:
   - Observation 1.3 shows `TestQueryEngineSemantics` passed all 5 tests. `LocalTableQuery` correctly handles `.eq()` type normalization between `int` and `str`, evaluates `.in_()` with numbers, strings, and empty arrays, sorts numeric columns (`rank`, `points`) by numerical magnitude rather than ASCII lexicography, and supports PostgREST join emulation.

---

## 3. Caveats

1. **Concurrency Stress**: Concurrent process write contention (e.g. 50 parallel workers hammering SQLite) was not evaluated under high lock contention, as `LocalSupabaseClient` relies on single threading locks (`_lock = threading.Lock()`) which protect intra-process threads but not inter-process writes.
2. **Review-Only Constraint Respected**: As mandated by the challenger protocol, no implementation code in `local_supabase_client.py`, `academic_router.py`, or `platform_local.db` was modified. All findings were tested using independent generators, forensic inspections, and isolated temporary database copies in `tests/test_adversarial_db_m1.py`.

---

## 4. Conclusion

**Authoritative Empirical Verdict**: **REQUEST_CHANGES**

Worker M1's implementation has achieved great progress:
- Pure canonical seed definitions across courses, modules (Units -> Modules -> Topics), resources, exams, submissions, CTF targets, and scoreboards are comprehensive and architecturally sound.
- Query engine methods (`.eq()`, `.in_()`, `.order()`, `.limit()`) handle numeric values and PostgREST joins cleanly.
- Full table wipe self-healing succeeds when tables are completely empty.

However, changes are required before Milestone 1 can be formally certified:

### Required Changes for Worker M1:
1. **Harmonize Self-Healing in `local_supabase_client.py`**:
   Refactor `_ensure_complete_seed_data` so that **all** tables iterate by canonical item ID rather than `COUNT(*) == 0` or single-ID checks. Specifically:
   - For `course_modules`: Iterate `for mod in DEFAULT_MODULES:` and insert if `SELECT COUNT(*) FROM course_modules WHERE id = mod['id']` is 0. This guarantees that CSE 3205 and CSE 4101 modules heal independently if partially deleted.
   - For `course_resources`: Iterate `for res in DEFAULT_RESOURCES:` checking by `res["id"]`.
   - For `exam_questions`: Iterate `for q in DEFAULT_EXAM_QUESTIONS:` checking by `q["id"]`.
   - For `ctf_challenges`: Iterate `for chal in DEFAULT_CHALLENGES:` checking by `chal["id"]`.
   - For `scoreboard`: Iterate `for score in DEFAULT_SCOREBOARD:` checking by `score["id"]`.
2. **Sanitize `platform_local.db`**:
   - Purge the orphaned module `01a12bc4-df20-7b92-ba1b-7df2fd2773d6` with dangling parent `99999999-9999-9999-9999-999999999999`.
   - Update or purge the 3 legacy submissions with `memory_usage_kb == 0.0` so runtime telemetry tags display properly across all gradebook views.
3. **Validate `parent_id` in `academic_router.py`**:
   - In `teacher_create_module` (line 848), if `body.get("parent_id")` is provided, verify that the parent exists in `course_modules` and matches `course_offering_id` before inserting; return HTTP 400 if invalid.

---

## 5. Verification Method

To independently verify all findings and test cases:

1. **Run Full Adversarial Empirical Test Suite**:
   ```powershell
   pytest tests/test_adversarial_db_m1.py -v
   ```
   **Expected**: 14 passed in ~12 seconds. Confirms canonical tree integrity, surfaces live DB anomalies, proves the partial wipe vulnerability, and validates query engine semantics.

2. **Verify Live Database Orphaned Module**:
   ```powershell
   python -c "import sqlite3, json; conn = sqlite3.connect('src/api-gateway/platform_local.db'); rows = [json.loads(r[0]) for r in conn.cursor().execute('SELECT data FROM course_modules').fetchall()]; orphans = [r for r in rows if r.get('parent_id') == '99999999-9999-9999-9999-999999999999']; print('Found orphans:', len(orphans))"
   ```
   **Expected**: `Found orphans: 1`.

3. **Verify Zero-Memory Submissions in Live Database**:
   ```powershell
   python -c "import sqlite3, json; conn = sqlite3.connect('src/api-gateway/platform_local.db'); rows = [json.loads(r[0]) for r in conn.cursor().execute('SELECT data FROM submissions').fetchall()]; zeros = [r for r in rows if r.get('memory_usage_kb') == 0.0]; print('Zero memory submissions:', len(zeros))"
   ```
   **Expected**: `Zero memory submissions: 3`.

4. **Verify Partial Module Wipe Failure**:
   ```powershell
   python -c "import os, tempfile, sqlite3, sys; sys.path.insert(0, 'src/api-gateway/src'); from infrastructure.local_supabase_client import LocalSupabaseClient, OFFERING_3205_ID; tdir = tempfile.mkdtemp(); db = os.path.join(tdir, 't.db'); c = LocalSupabaseClient(db); conn = sqlite3.connect(db); conn.cursor().execute(\"DELETE FROM course_modules WHERE id LIKE '3205%'\"); conn.commit(); conn.close(); c2 = LocalSupabaseClient(db); mods = c2.table('course_modules').select('*').eq('course_offering_id', OFFERING_3205_ID).execute().data; print('CSE 3205 restored count:', len(mods))"
   ```
   **Expected**: `CSE 3205 restored count: 0` (demonstrates that partial deletion does not heal).
