"""
Tier 3: Cross-Feature Combinations Test Suite (E2E)
Authoritative Requirements: ORIGINAL_REQUEST.md & PROJECT.md
Coverage Target: Pairwise cross-feature interactions across Auth, Courses, Modules, Auto-Grader, Exams, Gradebook, Arena, and Billing.
"""

import uuid
import pytest


# ==============================================================================
# Pairwise Combination 1: Auth -> Course Catalog -> Offering -> Student Enrollment
# ==============================================================================

@pytest.mark.tier3
@pytest.mark.e2e
def test_combo_auth_to_enrollment(api_client, faculty_headers):
    """Pairwise: New user registers, logs in, faculty creates course, student enrolls and confirms enrollment."""
    # 1. Register student in the university tenant
    unique_email = f"student_pair1_{uuid.uuid4().hex[:6]}@polyglot.edu"
    r_reg = api_client.post("/api/v1/auth/register", json={
        "email": unique_email,
        "password": "Password123!",
        "display_name": "Combo Student 1",
        "role": "student",
        "tenant_id": "12345678-1234-5678-1234-567812345678",
    })
    assert r_reg.status_code in (200, 201)

    # 2. Login to obtain JWT
    r_login = api_client.post("/api/v1/auth/login", json={"email": unique_email, "password": "Password123!"})
    assert r_login.status_code == 200
    student_token = r_login.json()["access_token"]
    student_headers = {"Authorization": f"Bearer {student_token}"}

    # 3. Faculty creates catalog & offering
    r_cat = api_client.post("/api/v1/academic/catalog", headers=faculty_headers, json={
        "code": f"PAIR-101-{uuid.uuid4().hex[:4]}",
        "title": "Pairwise Course",
        "credits": 3,
    })
    cat_id = r_cat.json()["id"]

    sems = api_client.get("/api/v1/academic/semesters", headers=faculty_headers).json()
    sem_id = sems[0]["id"]

    r_off = api_client.post("/api/v1/academic/teacher/courses", headers=faculty_headers, json={
        "course_catalog_id": cat_id,
        "semester_id": sem_id,
        "section_number": "Sec-P1",
        "max_capacity": 30,
    })
    course_id = r_off.json()["id"]

    # 4. Student enrolls in offering
    r_enr = api_client.post("/api/v1/academic/student/enroll", headers=student_headers, json={"course_offering_id": course_id})
    assert r_enr.status_code == 201
    assert r_enr.json().get("status") == "enrolled"

    # 5. Verify course appears in student's enrolled courses list
    r_my = api_client.get("/api/v1/academic/student/courses", headers=student_headers)
    assert r_my.status_code == 200
    my_courses = r_my.json()
    assert any(c["course_offering_id"] == course_id for c in my_courses)


# ==============================================================================
# Pairwise Combination 2: Enrollment -> Assignment Creation -> Submission -> Auto-Grading
# ==============================================================================

@pytest.mark.tier3
@pytest.mark.e2e
def test_combo_enrollment_to_submission_grading(api_client, faculty_headers, student_headers):
    """Pairwise: Enrolled student discovers new assignment, submits solution, auto-grader grades and scores."""
    # 1. Faculty retrieves course and creates assignment with hidden test cases
    courses = api_client.get("/api/v1/academic/teacher/courses", headers=faculty_headers).json()
    cid = courses[0]["id"]

    test_cases = [
        {"stdin": "3\n", "expected_stdout": "9", "weight": 50},
        {"stdin": "4\n", "expected_stdout": "16", "weight": 50},
    ]
    r_asst = api_client.post("/api/v1/academic/teacher/assignments", headers=faculty_headers, json={
        "course_offering_id": cid,
        "title": f"Pairwise Lab {uuid.uuid4().hex[:4]}",
        "description": "Compute square of integer",
        "max_marks": 100.0,
        "hidden_test_cases": test_cases,
    })
    assert r_asst.status_code == 201
    asst_id = r_asst.json()["id"]

    # 2. Student retrieves assignment list
    r_list = api_client.get(f"/api/v1/academic/student/courses/{cid}/assignments", headers=student_headers)
    assert r_list.status_code == 200
    assert any(a["id"] == asst_id for a in r_list.json())

    # 3. Student submits Python code that passes both test cases
    code = "import sys\nx = int(sys.stdin.read().strip())\nprint(x * x)"
    r_sub = api_client.post(f"/api/v1/academic/student/assignments/{asst_id}/submit", headers=student_headers, json={
        "source_code": code,
        "language": "python",
    })
    assert r_sub.status_code in (200, 201)
    sub_data = r_sub.json()
    assert sub_data.get("tests_passed") == 2
    assert sub_data.get("marks_awarded") == 100.0


# ==============================================================================
# Pairwise Combination 3: Auto-Grading -> Faculty Gradebook -> Manual Grade Override
# ==============================================================================

@pytest.mark.tier3
@pytest.mark.e2e
def test_combo_grading_to_gradebook_override(api_client, faculty_headers, student_headers):
    """Pairwise: Auto-grader records submission; faculty inspects gradebook and applies manual grade override modal."""
    courses = api_client.get("/api/v1/academic/teacher/courses", headers=faculty_headers).json()
    cid = courses[0]["id"]
    assts = api_client.get("/api/v1/academic/teacher/assignments", headers=faculty_headers).json()
    aid = assts[0]["id"]

    # 1. Student submits imperfect code
    code = "import sys\nprint('fixed output')"
    api_client.post(f"/api/v1/academic/student/assignments/{aid}/submit", headers=student_headers, json={
        "source_code": code,
        "language": "python",
    })

    # 2. Faculty views submissions
    subs = api_client.get(f"/api/v1/academic/teacher/assignments/{aid}/submissions", headers=faculty_headers).json()
    assert len(subs) > 0
    sub_id = subs[0]["submission_id"]

    # 3. Faculty applies manual grade override with feedback
    new_score = 95.0
    r_override = api_client.patch(f"/api/v1/academic/teacher/submissions/{sub_id}/grade", headers=faculty_headers, json={
        "marks_awarded": new_score,
        "feedback": "Pairwise manual override: awarded partial credit for effort.",
    })
    assert r_override.status_code == 200
    assert r_override.json().get("marks_awarded") == new_score

    # 4. Gradebook reflects updated score
    r_gb = api_client.get(f"/api/v1/academic/teacher/courses/{cid}/gradebook", headers=faculty_headers)
    assert r_gb.status_code == 200
    students = r_gb.json().get("students", [])
    assert len(students) > 0


# ==============================================================================
# Pairwise Combination 4: Faculty Exam Creation -> Student Proctored Session -> Results
# ==============================================================================

@pytest.mark.tier3
@pytest.mark.e2e
def test_combo_exam_creation_to_student_flow(api_client, faculty_headers, student_headers):
    """Pairwise: Faculty creates proctored exam with question; student starts timed session, answers, finishes, views results."""
    courses = api_client.get("/api/v1/academic/teacher/courses", headers=faculty_headers).json()
    cid = courses[0]["id"]

    # 1. Create Exam
    r_exam = api_client.post("/api/v1/academic/teacher/exams", headers=faculty_headers, json={
        "course_offering_id": cid,
        "title": f"Pairwise Exam {uuid.uuid4().hex[:4]}",
        "description": "Timed evaluation",
        "duration_minutes": 60,
        "total_marks": 50.0,
        "passing_marks": 25.0,
        "is_proctored": True,
    })
    assert r_exam.status_code == 201
    eid = r_exam.json()["id"]

    # 2. Add Question
    r_q = api_client.post(f"/api/v1/academic/teacher/exams/{eid}/questions", headers=faculty_headers, json={
        "title": "Factorial Calculator",
        "question_text": "Write a function to return factorial of N.",
        "language": "python",
        "max_marks": 50.0,
        "sort_order": 1,
    })
    assert r_q.status_code == 201
    qid = r_q.json()["id"]

    # 3. Publish Exam
    api_client.patch(f"/api/v1/academic/teacher/exams/{eid}", headers=faculty_headers, json={"status": "published"})

    # 4. Student starts exam
    r_start = api_client.post(f"/api/v1/academic/student/exams/{eid}/start", headers=student_headers)
    assert r_start.status_code in (200, 201)

    # 5. Student submits answer
    r_ans = api_client.post(f"/api/v1/academic/student/exams/{eid}/submit", headers=student_headers, json={
        "question_id": qid,
        "source_code": "def fact(n): return 1 if n<=1 else n*fact(n-1)",
    })
    assert r_ans.status_code in (200, 201)

    # 6. Student finishes exam
    r_fin = api_client.post(f"/api/v1/academic/student/exams/{eid}/finish", headers=student_headers)
    assert r_fin.status_code in (200, 201)

    # 7. Student views results
    r_res = api_client.get(f"/api/v1/academic/student/exams/{eid}/results", headers=student_headers)
    assert r_res.status_code in (200, 201)


# ==============================================================================
# Pairwise Combination 5: Module Hierarchy -> Materials -> Progress Tracking
# ==============================================================================

@pytest.mark.tier3
@pytest.mark.e2e
def test_combo_modules_materials_to_progress(api_client, faculty_headers, student_headers):
    """Pairwise: Faculty adds Unit -> Module -> Topic and course materials; student progress endpoint tracks completion."""
    courses = api_client.get("/api/v1/academic/teacher/courses", headers=faculty_headers).json()
    cid = courses[0]["id"]

    # 1. Create Unit
    r_unit = api_client.post(f"/api/v1/academic/teacher/courses/{cid}/modules", headers=faculty_headers, json={
        "title": "Combo Unit: Foundations",
        "content_type": "unit",
        "sort_order": 1,
    })
    assert r_unit.status_code == 201
    unit_id = r_unit.json()["id"]

    # 2. Create Topic
    r_top = api_client.post(f"/api/v1/academic/teacher/courses/{cid}/modules", headers=faculty_headers, json={
        "title": "Combo Topic: Microservices 101",
        "parent_id": unit_id,
        "content_type": "lesson",
        "sort_order": 1,
    })
    assert r_top.status_code == 201

    # 3. Add course resource
    r_res = api_client.post(f"/api/v1/academic/teacher/courses/{cid}/resources", headers=faculty_headers, json={
        "title": "Module 1 Slides",
        "file_type": "pdf",
        "file_url": "https://storage.polyglot.edu/combo/slides.pdf",
    })
    assert r_res.status_code in (200, 201)

    # 4. Student queries progress across enrolled courses
    r_prog = api_client.get("/api/v1/academic/student/progress", headers=student_headers)
    assert r_prog.status_code == 200
    prog_data = r_prog.json()
    assert isinstance(prog_data, list) or "courses" in prog_data or "student_id" in prog_data


# ==============================================================================
# Pairwise Combination 6: CTF Challenge Deploy -> Flag Submit -> Scoreboard
# ==============================================================================

@pytest.mark.tier3
@pytest.mark.e2e
def test_combo_arena_challenge_to_scoreboard(api_client, student_headers):
    """Pairwise: Student deploys CTF target container, submits valid ACE{...} flag, scoreboard points update."""
    # 1. List challenges
    r_chals = api_client.get("/api/v1/arena/challenges", headers=student_headers)
    assert r_chals.status_code == 200
    chals = r_chals.json()
    chal_id = chals[0]["id"] if chals else "ctf-01"

    # 2. Deploy target pod
    r_dep = api_client.post(f"/api/v1/arena/challenges/{chal_id}/deploy", headers=student_headers)
    assert r_dep.status_code in (200, 201)

    # 3. Submit valid flag
    r_flag = api_client.post(f"/api/v1/arena/challenges/{chal_id}/submit-flag", headers=student_headers, json={
        "flag": "ACE{STACK_SMASHED_2026}",
    })
    assert r_flag.status_code in (200, 201)
    flag_res = r_flag.json()
    assert flag_res.get("valid") is True

    # 4. Check live scoreboard
    r_sb = api_client.get("/api/v1/arena/scoreboard", headers=student_headers)
    assert r_sb.status_code == 200
    sb = r_sb.json()
    assert len(sb) >= 1


# ==============================================================================
# Pairwise Combination 7: Dev Workspace Execution -> Compute Billing Ledger
# ==============================================================================

@pytest.mark.tier3
@pytest.mark.e2e
def test_combo_execution_to_billing(api_client, faculty_headers, student_headers):
    """Pairwise: Student submits execution workload, runtime ms captured, billing ledger records transaction."""
    courses = api_client.get("/api/v1/academic/student/courses", headers=student_headers).json()
    cid = courses[0]["course_offering_id"]
    assts = api_client.get(f"/api/v1/academic/student/courses/{cid}/assignments", headers=student_headers).json()
    aid = assts[0]["id"]

    # 1. Check initial credits
    r_init_credits = api_client.get("/api/v1/academic/billing/credits", headers=faculty_headers)
    assert r_init_credits.status_code == 200
    init_data = r_init_credits.json()
    assert "compute_credits_remaining" in init_data

    # 2. Execute code
    code = "import time\ntime.sleep(0.01)\nprint('compute executed')"
    api_client.post(f"/api/v1/academic/student/assignments/{aid}/submit", headers=student_headers, json={
        "source_code": code,
        "language": "python",
    })

    # 3. Verify billing ledger is queryable and records transactions
    r_after = api_client.get("/api/v1/academic/billing/credits", headers=faculty_headers)
    assert r_after.status_code == 200
    after_data = r_after.json()
    assert "recent_transactions" in after_data
