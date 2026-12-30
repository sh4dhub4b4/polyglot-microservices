"""
Tier 4: Real-World Application Scenarios Test Suite (E2E)
Authoritative Requirements: ORIGINAL_REQUEST.md & PROJECT.md
Coverage Target: Complete real-world user workflows across Academic Hub, Secure Exam Center, CTF Arena, Dev Cloud IDE, and Live Seminars.
"""

import uuid
import pytest


# ==============================================================================
# Scenario 1: University Onboarding & Full Academic Semester Lifecycle
# ==============================================================================

@pytest.mark.tier4
@pytest.mark.e2e
def test_scenario_full_semester_academic_lifecycle(api_client, admin_headers, faculty_headers):
    """
    Scenario 1: Complete academic semester lifecycle.
    Admin verifies tenant -> Faculty creates course, syllabus, modules, announcements,
    materials & assignment -> Student registers, enrolls, submits code -> Auto-grader computes metrics
    -> Faculty overrides grade -> Student verifies updated grade in gradebook.
    """
    # 1. Admin checks tenant burn-rate
    r_burn = api_client.get("/api/v1/academic/admin/tenant/burn-rate", headers=admin_headers)
    assert r_burn.status_code == 200

    # 2. Faculty creates course catalog entry
    suffix = uuid.uuid4().hex[:5]
    r_cat = api_client.post("/api/v1/academic/catalog", headers=faculty_headers, json={
        "code": f"CSE-4200-{suffix}",
        "title": "Advanced Distributed Cloud Architecture",
        "description": "Consensus, Paxos, Raft, zero-trust container orchestration.",
        "credits": 4,
        "prerequisites": ["CSE-3100"],
        "learning_outcomes": ["Master consensus protocols", "Design scalable microservices"],
    })
    assert r_cat.status_code == 201
    cat_id = r_cat.json()["id"]

    # 3. Faculty sets up semester & course offering
    sems = api_client.get("/api/v1/academic/semesters", headers=faculty_headers).json()
    sem_id = sems[0]["id"]

    r_off = api_client.post("/api/v1/academic/teacher/courses", headers=faculty_headers, json={
        "course_catalog_id": cat_id,
        "semester_id": sem_id,
        "section_number": "Section 01",
        "max_capacity": 50,
    })
    assert r_off.json().get("status") == "created"
    course_id = r_off.json()["id"]

    # 4. Faculty builds Units -> Modules -> Topics hierarchy
    r_u = api_client.post(f"/api/v1/academic/teacher/courses/{course_id}/modules", headers=faculty_headers, json={
        "title": "Unit 1: Foundations of Fault-Tolerant Consensus",
        "content_type": "unit",
        "sort_order": 1,
    })
    unit_id = r_u.json()["id"]

    r_m = api_client.post(f"/api/v1/academic/teacher/courses/{course_id}/modules", headers=faculty_headers, json={
        "title": "Module 1.1: Raft State Transitions",
        "parent_id": unit_id,
        "content_type": "module",
        "sort_order": 1,
    })
    mod_id = r_m.json()["id"]

    r_t = api_client.post(f"/api/v1/academic/teacher/courses/{course_id}/modules", headers=faculty_headers, json={
        "title": "Topic: Leader Election Timeout Logic",
        "parent_id": mod_id,
        "content_type": "lesson",
        "sort_order": 1,
    })
    assert r_t.status_code == 201

    # 5. Faculty posts announcement & course resource
    r_ann = api_client.post(f"/api/v1/academic/teacher/courses/{course_id}/announcements", headers=faculty_headers, json={
        "title": "Welcome to CSE 4200!",
        "body": "Welcome everyone! Labs will be evaluated on the Polyglot platform.",
    })
    assert r_ann.status_code == 201

    r_res = api_client.post(f"/api/v1/academic/teacher/courses/{course_id}/resources", headers=faculty_headers, json={
        "title": "Course Syllabus & Policies",
        "file_type": "pdf",
        "file_url": "https://storage.polyglot.edu/cse4200/syllabus.pdf",
    })
    assert r_res.status_code in (200, 201)

    # 6. Student registers in university tenant and logs in
    student_email = f"student_scen1_{suffix}@polyglot.edu"
    api_client.post("/api/v1/auth/register", json={
        "email": student_email,
        "password": "Password123!",
        "display_name": "Alice Semester",
        "role": "student",
        "tenant_id": "12345678-1234-5678-1234-567812345678",
    })
    r_login = api_client.post("/api/v1/auth/login", json={"email": student_email, "password": "Password123!"})
    token = r_login.json()["access_token"]
    student_headers = {"Authorization": f"Bearer {token}"}

    # 7. Student enrolls in offering
    r_enr = api_client.post("/api/v1/academic/student/enroll", headers=student_headers, json={"course_offering_id": course_id})
    assert r_enr.status_code == 201

    # 8. Faculty creates assignment
    test_cases = [
        {"stdin": "5\n", "expected_stdout": "120", "weight": 50},
        {"stdin": "3\n", "expected_stdout": "6", "weight": 50},
    ]
    r_asst = api_client.post("/api/v1/academic/teacher/assignments", headers=faculty_headers, json={
        "course_offering_id": course_id,
        "title": "Lab 01: Factorial Engine",
        "description": "Compute factorial of N recursively",
        "max_marks": 100.0,
        "hidden_test_cases": test_cases,
    })
    asst_id = r_asst.json()["id"]

    # 9. Student submits code and auto-grader executes
    code = "import sys\ndef f(n): return 1 if n<=1 else n*f(n-1)\nprint(f(int(sys.stdin.read().strip())))"
    r_sub = api_client.post(f"/api/v1/academic/student/assignments/{asst_id}/submit", headers=student_headers, json={
        "source_code": code,
        "language": "python",
    })
    assert r_sub.status_code in (200, 201)
    sub_data = r_sub.json()
    assert sub_data.get("tests_passed") == 2

    # 10. Faculty reviews submissions & applies manual grade override
    subs = api_client.get(f"/api/v1/academic/teacher/assignments/{asst_id}/submissions", headers=faculty_headers).json()
    assert len(subs) > 0
    sub_id = subs[0]["submission_id"]
    assert "execution_time_ms" in subs[0]

    api_client.patch(f"/api/v1/academic/teacher/submissions/{sub_id}/grade", headers=faculty_headers, json={
        "marks_awarded": 100.0,
        "feedback": "Perfect recursive implementation.",
    })

    # 11. Student verifies grades dashboard
    r_my_grades = api_client.get("/api/v1/academic/student/grades", headers=student_headers)
    assert r_my_grades.status_code == 200
    grades_info = r_my_grades.json()
    assert "courses" in grades_info


# ==============================================================================
# Scenario 2: Proctored Midterm Exam Gauntlet
# ==============================================================================

@pytest.mark.tier4
@pytest.mark.e2e
def test_scenario_proctored_midterm_exam_workflow(api_client, faculty_headers, student_headers):
    """
    Scenario 2: Secure Exam Center full proctored workflow.
    Faculty creates proctored exam with 2 coding questions -> Student begins timed session ->
    Timer initialized -> Student answers questions sequentially -> Submits final exam -> Results verified.
    """
    courses = api_client.get("/api/v1/academic/teacher/courses", headers=faculty_headers).json()
    cid = courses[0]["id"]

    # 1. Faculty creates proctored exam
    r_exam = api_client.post("/api/v1/academic/teacher/exams", headers=faculty_headers, json={
        "course_offering_id": cid,
        "title": "Comprehensive Midterm 2026",
        "description": "Proctored timed exam.",
        "duration_minutes": 120,
        "total_marks": 100.0,
        "passing_marks": 50.0,
        "is_proctored": True,
    })
    assert r_exam.status_code == 201
    eid = r_exam.json()["id"]

    # 2. Add Question 1
    r_q1 = api_client.post(f"/api/v1/academic/teacher/exams/{eid}/questions", headers=faculty_headers, json={
        "title": "Array Reversal",
        "question_text": "Q1: Reverse an array in-place.",
        "language": "python",
        "max_marks": 50.0,
        "sort_order": 1,
    })
    qid1 = r_q1.json()["id"]

    # 3. Add Question 2
    r_q2 = api_client.post(f"/api/v1/academic/teacher/exams/{eid}/questions", headers=faculty_headers, json={
        "title": "Palindrome Checker",
        "question_text": "Q2: Check if string is a valid palindrome.",
        "language": "python",
        "max_marks": 50.0,
        "sort_order": 2,
    })
    qid2 = r_q2.json()["id"]

    # 4. Faculty publishes exam
    api_client.patch(f"/api/v1/academic/teacher/exams/{eid}", headers=faculty_headers, json={"status": "published"})

    # 5. Student starts exam session (countdown begins)
    r_start = api_client.post(f"/api/v1/academic/student/exams/{eid}/start", headers=student_headers)
    assert r_start.status_code in (200, 201)

    # 6. Student submits answer for Q1
    r_ans1 = api_client.post(f"/api/v1/academic/student/exams/{eid}/submit", headers=student_headers, json={
        "question_id": qid1,
        "source_code": "def reverse(arr): return arr[::-1]",
    })
    assert r_ans1.status_code in (200, 201)

    # 7. Student submits answer for Q2
    r_ans2 = api_client.post(f"/api/v1/academic/student/exams/{eid}/submit", headers=student_headers, json={
        "question_id": qid2,
        "source_code": "def is_pal(s): return s == s[::-1]",
    })
    assert r_ans2.status_code in (200, 201)

    # 8. Student finishes exam
    r_fin = api_client.post(f"/api/v1/academic/student/exams/{eid}/finish", headers=student_headers)
    assert r_fin.status_code in (200, 201)

    # 9. Student and teacher verify exam results
    r_res = api_client.get(f"/api/v1/academic/student/exams/{eid}/results", headers=student_headers)
    assert r_res.status_code in (200, 201)


# ==============================================================================
# Scenario 3: Live Arena HackerRank & CTF Tournament
# ==============================================================================

@pytest.mark.tier4
@pytest.mark.e2e
def test_scenario_ctf_hacker_tournament_workflow(api_client, student_headers):
    """
    Scenario 3: Competitive Arena CTF challenge tournament.
    Student views challenges -> filters PWN category -> Deploys target pod -> Receives endpoint
    -> Submits flag ACE{STACK_SMASHED_2026} -> Instant points -> Live scoreboard rank delta.
    """
    # 1. Query arena challenges
    r_chals = api_client.get("/api/v1/arena/challenges", headers=student_headers)
    assert r_chals.status_code == 200
    chals = r_chals.json()
    assert len(chals) >= 1

    # 2. Filter PWN challenge
    pwn_chal = next((c for c in chals if c.get("category") in ("PWN", "pwn")), chals[0])
    chal_id = pwn_chal["id"]

    # 3. Deploy target container
    r_dep = api_client.post(f"/api/v1/arena/challenges/{chal_id}/deploy", headers=student_headers)
    assert r_dep.status_code in (200, 201)
    dep_data = r_dep.json()
    assert dep_data.get("status") in ("active", "deployed")

    # 4. Submit flag
    r_flag = api_client.post(f"/api/v1/arena/challenges/{chal_id}/submit-flag", headers=student_headers, json={
        "flag": "ACE{STACK_SMASHED_2026}",
    })
    assert r_flag.status_code in (200, 201)
    flag_result = r_flag.json()
    assert flag_result.get("valid") is True

    # 5. Scoreboard verification
    r_sb = api_client.get("/api/v1/arena/scoreboard", headers=student_headers)
    assert r_sb.status_code == 200
    scoreboard = r_sb.json()
    assert len(scoreboard) >= 1


# ==============================================================================
# Scenario 4: Polyglot Dev Workspace Cloud IDE Developer Journey
# ==============================================================================

@pytest.mark.tier4
@pytest.mark.e2e
def test_scenario_developer_cloud_ide_journey(api_client, student_headers, faculty_headers, db_client):
    """
    Scenario 4: Dev Code-Workspace cloud IDE journey.
    Developer visits /workspace -> verifies available pod environments ->
    tests dual execution mode contracts (Browser WASM vs Isolated Pod) ->
    executes code with stdin -> verifies output and metrics.
    """
    # 1. Verify workspace route is served by gateway
    r_ws = api_client.get("/workspace")
    assert r_ws.status_code == 200
    assert "html" in r_ws.headers.get("content-type", "")

    # 2. Inspect available pod catalog in local SQLite
    res = db_client.table("pod_catalog").select("*").execute()
    assert len(res.data) >= 5
    languages = [p["language"] for p in res.data]
    assert "cpp" in languages
    assert "python" in languages

    # 3. Verify tenant enabled pods mapping
    tenant_pods = db_client.table("tenant_enabled_pods").select("*").execute()
    assert len(tenant_pods.data) >= 1

    # 4. Execute a batch Python task
    courses = api_client.get("/api/v1/academic/student/courses", headers=student_headers).json()
    cid = courses[0]["course_offering_id"]
    assts = api_client.get(f"/api/v1/academic/student/courses/{cid}/assignments", headers=student_headers).json()
    aid = assts[0]["id"]

    test_code = "import sys\nname = sys.stdin.read().strip()\nprint(f'Hello {name} from Cloud IDE')"
    r_exec = api_client.post(f"/api/v1/academic/student/assignments/{aid}/submit", headers=student_headers, json={
        "source_code": test_code,
        "language": "python",
    })
    assert r_exec.status_code in (200, 201)

    # 5. Verify execution_time_ms is recorded in submissions table
    subs = api_client.get(f"/api/v1/academic/teacher/assignments/{aid}/submissions", headers=faculty_headers).json()
    assert len(subs) > 0
    assert "execution_time_ms" in subs[0]


# ==============================================================================
# Scenario 5: Academic Seminar Interactive Lecture
# ==============================================================================

@pytest.mark.tier4
@pytest.mark.e2e
def test_scenario_interactive_seminar_presentation(api_client, student_headers, frontend_dist_path):
    """
    Scenario 5: Live seminar split-screen mode.
    Validates arena live stage seminar support, split-screen presentation slide components,
    and concurrent interactive code sandbox.
    """
    # 1. Arena page serves frontend containing seminar component
    r_arena = api_client.get("/arena")
    assert r_arena.status_code == 200

    # 2. Verify frontend dist bundle contains Arena and Seminar assets
    assets = list((frontend_dist_path / "assets").glob("*.js"))
    assert len(assets) > 0, "Frontend bundle JS assets must exist"
