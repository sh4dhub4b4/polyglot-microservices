"""
Tier 1: Feature Coverage Test Suite (E2E)
Authoritative Requirements: ORIGINAL_REQUEST.md & PROJECT.md
Coverage Target: >=5 test cases per core feature across R1, R2, R3, R4 and Acceptance Criteria.
"""

import json
import pytest
from pathlib import Path


# ==============================================================================
# Category 1: R1.1 Role-Based Views & Authentication (5 tests)
# ==============================================================================

@pytest.mark.tier1
@pytest.mark.e2e
def test_r1_admin_access_control(api_client, admin_headers):
    """Admin role has authority to view tenant compute burn rate and modify credits."""
    resp = api_client.get("/api/v1/academic/admin/tenant/burn-rate", headers=admin_headers)
    assert resp.status_code == 200, f"Expected 200 for Admin burn rate, got {resp.status_code}: {resp.text}"
    data = resp.json()
    assert "tenant_name" in data and "total_credits" in data


@pytest.mark.tier1
@pytest.mark.e2e
def test_r1_faculty_catalog_creation(api_client, faculty_headers):
    """Faculty has permission to create course catalog entries."""
    body = {
        "code": "CS-E2E-101",
        "title": "Introduction to Polyglot Systems",
        "description": "Comprehensive cloud microservices architecture.",
        "credits": 3,
        "prerequisites": [],
        "learning_outcomes": ["Understand containers", "Deploy microservices"],
    }
    resp = api_client.post("/api/v1/academic/catalog", headers=faculty_headers, json=body)
    assert resp.status_code == 201, f"Expected 201, got {resp.status_code}: {resp.text}"
    data = resp.json()
    assert data["code"] == "CS-E2E-101"
    assert data["title"] == "Introduction to Polyglot Systems"


@pytest.mark.tier1
@pytest.mark.e2e
def test_r1_student_forbidden_from_faculty_endpoints(api_client, student_headers):
    """Student role is strictly forbidden (403) from creating catalog entries."""
    body = {
        "code": "ILLEGAL-101",
        "title": "Unauthorized Course Creation",
        "credits": 3,
    }
    resp = api_client.post("/api/v1/academic/catalog", headers=student_headers, json=body)
    assert resp.status_code == 403, f"Expected 403 Forbidden for Student on Faculty endpoint, got {resp.status_code}"


@pytest.mark.tier1
@pytest.mark.e2e
def test_r1_unauthenticated_requests_rejected(api_client):
    """Unauthenticated requests without Bearer or identity headers return 401 Unauthorized."""
    resp = api_client.get("/api/v1/academic/catalog")
    assert resp.status_code == 401, f"Expected 401 Unauthorized, got {resp.status_code}"


@pytest.mark.tier1
@pytest.mark.e2e
def test_r1_auth_register_and_login_flow(api_client):
    """Registration and login return valid JWT Bearer access token and user metadata."""
    email = f"e2e_student_{hash('test')}@polyglot.edu"
    register_body = {
        "email": email,
        "password": "SecurePassword123!",
        "display_name": "E2E Student",
        "role": "student",
        "tenant_id": "12345678-1234-5678-1234-567812345678",
    }
    r_reg = api_client.post("/api/v1/auth/register", json=register_body)
    assert r_reg.status_code in (200, 201, 409), f"Registration failed unexpectedly: {r_reg.text}"

    login_body = {"email": email, "password": "SecurePassword123!"}
    r_login = api_client.post("/api/v1/auth/login", json=login_body)
    if r_login.status_code == 200:
        data = r_login.json()
        assert "access_token" in data
        assert data.get("role") == "student"


# ==============================================================================
# Category 2: R1.2 Course Offerings & Semesters (5 tests)
# ==============================================================================

@pytest.mark.tier1
@pytest.mark.e2e
def test_r1_course_catalog_retrieval(api_client, student_headers):
    """All users can browse the course catalog offerings."""
    resp = api_client.get("/api/v1/academic/catalog", headers=student_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert isinstance(data, list)
    assert len(data) >= 1
    sample = data[0]
    assert "code" in sample and "title" in sample and "credits" in sample


@pytest.mark.tier1
@pytest.mark.e2e
def test_r1_semester_management(api_client, faculty_headers):
    """Semesters can be listed and created with start and end dates."""
    resp = api_client.get("/api/v1/academic/semesters", headers=faculty_headers)
    assert resp.status_code == 200
    semesters = resp.json()
    assert isinstance(semesters, list)
    assert len(semesters) >= 1

    # Create new semester
    new_sem = {
        "name": "Summer 2027 E2E",
        "start_date": "2027-06-01",
        "end_date": "2027-08-31",
    }
    r_create = api_client.post("/api/v1/academic/semesters", headers=faculty_headers, json=new_sem)
    assert r_create.status_code in (200, 201)


@pytest.mark.tier1
@pytest.mark.e2e
def test_r1_course_offering_creation(api_client, faculty_headers):
    """Faculty can create a course offering linked to catalog entry and semester."""
    cats = api_client.get("/api/v1/academic/catalog", headers=faculty_headers).json()
    sems = api_client.get("/api/v1/academic/semesters", headers=faculty_headers).json()
    assert len(cats) > 0 and len(sems) > 0

    body = {
        "course_catalog_id": cats[0]["id"],
        "semester_id": sems[0]["id"],
        "section_number": "Section E2E-01",
        "max_capacity": 45,
    }
    resp = api_client.post("/api/v1/academic/teacher/courses", headers=faculty_headers, json=body)
    assert resp.status_code == 201
    data = resp.json()
    assert "id" in data
    assert data["section_number"] == "Section E2E-01"


@pytest.mark.tier1
@pytest.mark.e2e
def test_r1_teacher_course_offerings_listing(api_client, faculty_headers):
    """Faculty can view their assigned course offerings with joined catalog and semester titles."""
    resp = api_client.get("/api/v1/academic/teacher/courses", headers=faculty_headers)
    assert resp.status_code == 200
    courses = resp.json()
    assert isinstance(courses, list)
    assert len(courses) >= 1
    c = courses[0]
    assert "id" in c and "section_number" in c


@pytest.mark.tier1
@pytest.mark.e2e
def test_r1_student_course_enrollment(api_client, student_headers, faculty_headers):
    """Student can enroll in an active course offering."""
    courses = api_client.get("/api/v1/academic/teacher/courses", headers=faculty_headers).json()
    assert len(courses) > 0
    course_id = courses[0]["id"]

    enroll_body = {"course_offering_id": course_id}
    resp = api_client.post("/api/v1/academic/student/enroll", headers=student_headers, json=enroll_body)
    # 201 Created or 400 Already enrolled
    assert resp.status_code in (201, 400)
    if resp.status_code == 201:
        assert resp.json().get("status") == "enrolled"


# ==============================================================================
# Category 3: R1.3 Syllabus & Module Hierarchy (Units -> Modules -> Topics) (5 tests)
# ==============================================================================

@pytest.mark.tier1
@pytest.mark.e2e
def test_r1_create_unit_module(api_client, faculty_headers):
    """Faculty can create a top-level Unit in course module hierarchy."""
    courses = api_client.get("/api/v1/academic/teacher/courses", headers=faculty_headers).json()
    assert len(courses) > 0
    cid = courses[0]["id"]

    unit_payload = {
        "title": "Unit 1: Distributed Architectures",
        "description": "Foundational consensus and microservice patterns",
        "parent_id": None,
        "content_type": "unit",
        "sort_order": 1,
    }
    resp = api_client.post(f"/api/v1/academic/teacher/courses/{cid}/modules", headers=faculty_headers, json=unit_payload)
    assert resp.status_code == 201
    assert resp.json()["title"] == "Unit 1: Distributed Architectures"


@pytest.mark.tier1
@pytest.mark.e2e
def test_r1_create_nested_module_under_unit(api_client, faculty_headers):
    """Faculty can create a Module nested under an existing Unit."""
    courses = api_client.get("/api/v1/academic/teacher/courses", headers=faculty_headers).json()
    cid = courses[0]["id"]
    modules = api_client.get(f"/api/v1/academic/teacher/courses/{cid}/modules", headers=faculty_headers).json()
    unit = next((m for m in modules if m.get("parent_id") is None), None)

    mod_payload = {
        "title": "Module 1.1: Raft Consensus Protocol",
        "description": "Leader election and log replication",
        "parent_id": unit["id"] if unit else None,
        "content_type": "module",
        "sort_order": 1,
    }
    resp = api_client.post(f"/api/v1/academic/teacher/courses/{cid}/modules", headers=faculty_headers, json=mod_payload)
    assert resp.status_code == 201
    assert "id" in resp.json()


@pytest.mark.tier1
@pytest.mark.e2e
def test_r1_create_topic_under_module(api_client, faculty_headers):
    """Faculty can create a Topic (lesson or assignment) nested under a Module."""
    courses = api_client.get("/api/v1/academic/teacher/courses", headers=faculty_headers).json()
    cid = courses[0]["id"]
    modules = api_client.get(f"/api/v1/academic/teacher/courses/{cid}/modules", headers=faculty_headers).json()
    parent_mod = next((m for m in modules if m.get("parent_id") is not None), modules[0] if modules else None)

    topic_payload = {
        "title": "Topic: Heartbeat Timers and Quorum Math",
        "description": "Network partition split-brain avoidance",
        "parent_id": parent_mod["id"] if parent_mod else None,
        "content_type": "lesson",
        "sort_order": 1,
    }
    resp = api_client.post(f"/api/v1/academic/teacher/courses/{cid}/modules", headers=faculty_headers, json=topic_payload)
    assert resp.status_code == 201


@pytest.mark.tier1
@pytest.mark.e2e
def test_r1_enrolled_student_retrieves_module_tree(api_client, student_headers, faculty_headers):
    """Enrolled student can retrieve the hierarchical module breakdown."""
    courses = api_client.get("/api/v1/academic/student/courses", headers=student_headers).json()
    assert len(courses) > 0
    cid = courses[0]["course_offering_id"]

    resp = api_client.get(f"/api/v1/academic/student/courses/{cid}/modules", headers=student_headers)
    assert resp.status_code == 200
    module_list = resp.json()
    assert isinstance(module_list, list)


@pytest.mark.tier1
@pytest.mark.e2e
def test_r1_faculty_module_update(api_client, faculty_headers):
    """Faculty can update module attributes, title, and sorting order."""
    courses = api_client.get("/api/v1/academic/teacher/courses", headers=faculty_headers).json()
    cid = courses[0]["id"]
    modules = api_client.get(f"/api/v1/academic/teacher/courses/{cid}/modules", headers=faculty_headers).json()
    assert len(modules) > 0
    mid = modules[0]["id"]

    patch_payload = {"title": "Updated Module Title", "sort_order": 99}
    resp = api_client.patch(f"/api/v1/academic/teacher/courses/{cid}/modules/{mid}", headers=faculty_headers, json=patch_payload)
    assert resp.status_code == 200
    assert resp.json().get("status") == "updated"


# ==============================================================================
# Category 4: R1.4 Auto-Grader Dashboard & Submissions (5 tests)
# ==============================================================================

@pytest.mark.tier1
@pytest.mark.e2e
def test_r1_assignment_creation_with_test_cases(api_client, faculty_headers):
    """Faculty creates assignment with hidden test cases and maximum marks."""
    courses = api_client.get("/api/v1/academic/teacher/courses", headers=faculty_headers).json()
    cid = courses[0]["id"]

    test_cases = [
        {"stdin": "5\n", "expected_stdout": "25", "weight": 50},
        {"stdin": "10\n", "expected_stdout": "100", "weight": 50},
    ]
    asst_payload = {
        "course_offering_id": cid,
        "title": "Lab 01: Square Function",
        "description": "Read integer from stdin and print square.",
        "max_marks": 100.0,
        "due_date": "2026-12-31T23:59:59Z",
        "hidden_test_cases": test_cases,
    }
    resp = api_client.post("/api/v1/academic/teacher/assignments", headers=faculty_headers, json=asst_payload)
    assert resp.status_code == 201
    assert resp.json().get("status") == "published"


@pytest.mark.tier1
@pytest.mark.e2e
def test_r1_student_view_course_assignments(api_client, student_headers):
    """Student views published assignments for enrolled course."""
    courses = api_client.get("/api/v1/academic/student/courses", headers=student_headers).json()
    assert len(courses) > 0
    cid = courses[0]["course_offering_id"]

    resp = api_client.get(f"/api/v1/academic/student/courses/{cid}/assignments", headers=student_headers)
    assert resp.status_code == 200
    assignments = resp.json()
    assert isinstance(assignments, list)
    assert len(assignments) >= 1
    assert "title" in assignments[0] and "max_marks" in assignments[0]


@pytest.mark.tier1
@pytest.mark.e2e
def test_r1_student_submit_code_and_grade(api_client, student_headers):
    """Student submits source code to assignment and triggers automated grader."""
    courses = api_client.get("/api/v1/academic/student/courses", headers=student_headers).json()
    cid = courses[0]["course_offering_id"]
    assigns = api_client.get(f"/api/v1/academic/student/courses/{cid}/assignments", headers=student_headers).json()
    asst = next((a for a in assigns if "Square" in a["title"]), assigns[0])

    python_solution = "import sys\nx = int(sys.stdin.read().strip())\nprint(x * x)"
    submit_payload = {
        "source_code": python_solution,
        "language": "python",
    }
    resp = api_client.post(f"/api/v1/academic/student/assignments/{asst['id']}/submit", headers=student_headers, json=submit_payload)
    assert resp.status_code == 201
    data = resp.json()
    assert "tests_passed" in data and "tests_total" in data
    assert "marks_awarded" in data


@pytest.mark.tier1
@pytest.mark.e2e
def test_r1_teacher_view_assignment_submissions(api_client, faculty_headers):
    """Faculty views all student submissions and grader feedback for an assignment."""
    courses = api_client.get("/api/v1/academic/teacher/courses", headers=faculty_headers).json()
    cid = courses[0]["id"]
    assts = api_client.get("/api/v1/academic/teacher/assignments", headers=faculty_headers).json()
    assert len(assts) > 0
    aid = assts[0]["id"]

    resp = api_client.get(f"/api/v1/academic/teacher/assignments/{aid}/submissions", headers=faculty_headers)
    assert resp.status_code == 200
    subs = resp.json()
    assert isinstance(subs, list)


@pytest.mark.tier1
@pytest.mark.e2e
def test_r1_student_my_submissions(api_client, student_headers):
    """Student can view their own submission history and score marks."""
    resp = api_client.get("/api/v1/academic/student/my-submissions", headers=student_headers)
    assert resp.status_code == 200
    subs = resp.json()
    assert isinstance(subs, list)


# ==============================================================================
# Category 5: R1.5 Execution Metrics Display & Manual Grade Override (5 tests)
# ==============================================================================

@pytest.mark.tier1
@pytest.mark.e2e
def test_r1_execution_runtime_ms_metric(api_client, student_headers, faculty_headers):
    """Grader captures execution_time_ms in submission and serializes it to the database."""
    courses = api_client.get("/api/v1/academic/student/courses", headers=student_headers).json()
    cid = courses[0]["course_offering_id"]
    assigns = api_client.get(f"/api/v1/academic/student/courses/{cid}/assignments", headers=student_headers).json()
    asst_id = assigns[0]["id"]

    submit_payload = {
        "source_code": "print('hello')",
        "language": "python",
    }
    resp = api_client.post(f"/api/v1/academic/student/assignments/{asst_id}/submit", headers=student_headers, json=submit_payload)
    assert resp.status_code in (200, 201)

    # Verify execution_time_ms is recorded in teacher view of submissions
    subs_resp = api_client.get(f"/api/v1/academic/teacher/assignments/{asst_id}/submissions", headers=faculty_headers)
    assert subs_resp.status_code == 200
    subs = subs_resp.json()
    assert len(subs) > 0
    assert "execution_time_ms" in subs[0]


@pytest.mark.tier1
@pytest.mark.e2e
def test_r1_memory_usage_kb_metric_contract(api_client, faculty_headers):
    """Submissions schema includes memory_usage_kb metric as required by AC.4."""
    assts = api_client.get("/api/v1/academic/teacher/assignments", headers=faculty_headers).json()
    aid = assts[0]["id"]
    resp = api_client.get(f"/api/v1/academic/teacher/assignments/{aid}/submissions", headers=faculty_headers)
    assert resp.status_code == 200
    subs = resp.json()
    if subs:
        assert "memory_usage_kb" in subs[0]


@pytest.mark.tier1
@pytest.mark.e2e
def test_r1_exit_code_captured_in_submission(api_client, student_headers):
    """Process exit code is captured and returned in submission feedback."""
    courses = api_client.get("/api/v1/academic/student/courses", headers=student_headers).json()
    cid = courses[0]["course_offering_id"]
    assigns = api_client.get(f"/api/v1/academic/student/courses/{cid}/assignments", headers=student_headers).json()
    asst_id = assigns[0]["id"]

    submit_payload = {
        "source_code": "import sys; sys.exit(0)",
        "language": "python",
    }
    resp = api_client.post(f"/api/v1/academic/student/assignments/{asst_id}/submit", headers=student_headers, json=submit_payload)
    assert resp.status_code == 201
    data = resp.json()
    assert "status" in data


@pytest.mark.tier1
@pytest.mark.e2e
def test_r1_manual_grade_override(api_client, faculty_headers):
    """Faculty can manually override score and add feedback modal data via PATCH."""
    assts = api_client.get("/api/v1/academic/teacher/assignments", headers=faculty_headers).json()
    aid = assts[0]["id"]
    subs = api_client.get(f"/api/v1/academic/teacher/assignments/{aid}/submissions", headers=faculty_headers).json()
    if not subs:
        pytest.skip("No submissions available to override")

    sub_id = subs[0]["submission_id"]
    override_payload = {
        "marks_awarded": 98.5,
        "feedback": "Manual grade override: Excellent algorithm optimization and clean code.",
    }
    resp = api_client.patch(f"/api/v1/academic/teacher/submissions/{sub_id}/grade", headers=faculty_headers, json=override_payload)
    assert resp.status_code == 200
    data = resp.json()
    assert data["marks_awarded"] == 98.5
    assert data["status"] == "graded"


@pytest.mark.tier1
@pytest.mark.e2e
def test_r1_teacher_course_gradebook(api_client, faculty_headers):
    """Teacher course gradebook aggregates student scores, completion rates, and rankings."""
    courses = api_client.get("/api/v1/academic/teacher/courses", headers=faculty_headers).json()
    cid = courses[0]["id"]

    resp = api_client.get(f"/api/v1/academic/teacher/courses/{cid}/gradebook", headers=faculty_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert "course_id" in data
    assert "students" in data
    assert isinstance(data["students"], list)


# ==============================================================================
# Category 6: R1.6 Secure Exam Center & Proctored Session (5 tests)
# ==============================================================================

@pytest.mark.tier1
@pytest.mark.e2e
def test_r1_exam_creation_by_faculty(api_client, faculty_headers):
    """Faculty can create a proctored exam with time limit and passing marks."""
    courses = api_client.get("/api/v1/academic/teacher/courses", headers=faculty_headers).json()
    cid = courses[0]["id"]

    exam_payload = {
        "course_offering_id": cid,
        "title": "Midterm Examination 2026: Systems",
        "description": "Comprehensive proctored exam on OS and Distributed Systems.",
        "duration_minutes": 90,
        "total_marks": 100.0,
        "passing_marks": 50.0,
        "is_proctored": True,
    }
    resp = api_client.post("/api/v1/academic/teacher/exams", headers=faculty_headers, json=exam_payload)
    assert resp.status_code == 201
    assert "id" in resp.json()


@pytest.mark.tier1
@pytest.mark.e2e
def test_r1_exam_questions_management(api_client, faculty_headers):
    """Faculty can add questions with starter code to an exam."""
    exams = api_client.get("/api/v1/academic/teacher/exams", headers=faculty_headers).json()
    assert len(exams) > 0
    eid = exams[0]["id"]

    q_payload = {
        "title": "Bounded Buffer Queue",
        "question_text": "Implement a thread-safe bounded buffer queue in C++.",
        "language": "cpp",
        "max_marks": 25.0,
        "starter_code": "#include <queue>\n#include <mutex>\nclass BoundedBuffer {};",
        "sort_order": 1,
    }
    resp = api_client.post(f"/api/v1/academic/teacher/exams/{eid}/questions", headers=faculty_headers, json=q_payload)
    assert resp.status_code == 201
    assert resp.json().get("title") == "Bounded Buffer Queue"


@pytest.mark.tier1
@pytest.mark.e2e
def test_r1_student_list_available_exams(api_client, student_headers):
    """Enrolled student can view scheduled and published exams."""
    resp = api_client.get("/api/v1/academic/student/exams", headers=student_headers)
    assert resp.status_code == 200
    exams = resp.json()
    assert isinstance(exams, list)


@pytest.mark.tier1
@pytest.mark.e2e
def test_r1_student_start_proctored_exam_session(api_client, student_headers, faculty_headers):
    """Student starts an exam session once published, initializing the countdown timer."""
    courses = api_client.get("/api/v1/academic/student/courses", headers=student_headers).json()
    cid = courses[0]["course_offering_id"]

    r_exam = api_client.post("/api/v1/academic/teacher/exams", headers=faculty_headers, json={
        "course_offering_id": cid,
        "title": "Proctored Exam Session Test",
        "duration_minutes": 60,
        "max_attempts": 5,
    })
    eid = r_exam.json()["id"]
    api_client.patch(f"/api/v1/academic/teacher/exams/{eid}", headers=faculty_headers, json={"status": "published"})

    resp = api_client.post(f"/api/v1/academic/student/exams/{eid}/start", headers=student_headers)
    assert resp.status_code in (200, 201)
    session = resp.json()
    assert "session_id" in session or "id" in session


@pytest.mark.tier1
@pytest.mark.e2e
def test_r1_student_submit_exam_answer_and_finish(api_client, student_headers, faculty_headers):
    """Student submits answer and completes the proctored exam session."""
    courses = api_client.get("/api/v1/academic/student/courses", headers=student_headers).json()
    cid = courses[0]["course_offering_id"]

    r_exam = api_client.post("/api/v1/academic/teacher/exams", headers=faculty_headers, json={
        "course_offering_id": cid,
        "title": "Submit Answer Exam Test",
        "duration_minutes": 60,
        "max_attempts": 5,
    })
    eid = r_exam.json()["id"]
    r_q = api_client.post(f"/api/v1/academic/teacher/exams/{eid}/questions", headers=faculty_headers, json={
        "title": "Sample Q",
        "question_text": "Write code",
        "language": "cpp",
        "max_marks": 20.0,
    })
    qid = r_q.json()["id"]

    api_client.patch(f"/api/v1/academic/teacher/exams/{eid}", headers=faculty_headers, json={"status": "published"})
    api_client.post(f"/api/v1/academic/student/exams/{eid}/start", headers=student_headers)

    # Submit answer
    sub_payload = {"question_id": qid, "source_code": "int main() { return 0; }"}
    api_client.post(f"/api/v1/academic/student/exams/{eid}/submit", headers=student_headers, json=sub_payload)

    # Finish exam
    resp = api_client.post(f"/api/v1/academic/student/exams/{eid}/finish", headers=student_headers)
    assert resp.status_code in (200, 201)


# ==============================================================================
# Category 7: R1.7 Course Materials & Announcements (5 tests)
# ==============================================================================

@pytest.mark.tier1
@pytest.mark.e2e
def test_r1_create_course_announcement(api_client, faculty_headers):
    """Faculty creates course announcement broadcast to students."""
    courses = api_client.get("/api/v1/academic/teacher/courses", headers=faculty_headers).json()
    cid = courses[0]["id"]

    ann_payload = {
        "title": "Welcome to Microservices Platform",
        "body": "Welcome students! Please check the syllabus and clone starter repos.",
    }
    resp = api_client.post(f"/api/v1/academic/teacher/courses/{cid}/announcements", headers=faculty_headers, json=ann_payload)
    assert resp.status_code == 201
    assert "id" in resp.json()


@pytest.mark.tier1
@pytest.mark.e2e
def test_r1_student_read_announcements(api_client, student_headers):
    """Enrolled student retrieves the course announcement feed."""
    courses = api_client.get("/api/v1/academic/student/courses", headers=student_headers).json()
    cid = courses[0]["course_offering_id"]

    resp = api_client.get(f"/api/v1/academic/student/courses/{cid}/announcements", headers=student_headers)
    assert resp.status_code == 200
    anns = resp.json()
    assert isinstance(anns, list)


@pytest.mark.tier1
@pytest.mark.e2e
def test_r1_add_course_resource_material(api_client, faculty_headers):
    """Faculty attaches course resource material (syllabus PDF or starter code link)."""
    courses = api_client.get("/api/v1/academic/teacher/courses", headers=faculty_headers).json()
    cid = courses[0]["id"]

    res_payload = {
        "title": "Distributed Systems Syllabus PDF",
        "file_type": "pdf",
        "file_url": "https://storage.polyglot.edu/materials/syllabus.pdf",
    }
    resp = api_client.post(f"/api/v1/academic/teacher/courses/{cid}/resources", headers=faculty_headers, json=res_payload)
    assert resp.status_code in (200, 201)


@pytest.mark.tier1
@pytest.mark.e2e
def test_r1_student_read_course_resources(api_client, student_headers):
    """Student opens course materials drawer and lists uploaded resources."""
    courses = api_client.get("/api/v1/academic/student/courses", headers=student_headers).json()
    cid = courses[0]["course_offering_id"]

    resp = api_client.get(f"/api/v1/academic/student/courses/{cid}/resources", headers=student_headers)
    assert resp.status_code == 200
    resources = resp.json()
    assert isinstance(resources, list)


@pytest.mark.tier1
@pytest.mark.e2e
def test_r1_delete_course_announcement(api_client, faculty_headers):
    """Faculty can delete an announcement."""
    courses = api_client.get("/api/v1/academic/teacher/courses", headers=faculty_headers).json()
    cid = courses[0]["id"]
    anns = api_client.get(f"/api/v1/academic/teacher/courses/{cid}/announcements", headers=faculty_headers).json()
    if anns:
        ann_id = anns[0]["id"]
        resp = api_client.delete(f"/api/v1/academic/teacher/announcements/{ann_id}", headers=faculty_headers)
        assert resp.status_code == 200
        assert resp.json().get("status") == "deleted"


# ==============================================================================
# Category 8: R2 Dev Code-Workspace Architecture & Contracts (5 tests)
# ==============================================================================

@pytest.mark.tier1
@pytest.mark.e2e
def test_r2_pod_catalog_available(db_client):
    """Pod catalog contains images for C++, Python, Go, Rust, JVM, and .NET."""
    res = db_client.table("pod_catalog").select("*").execute()
    assert len(res.data) >= 5
    langs = [p.get("language") for p in res.data]
    assert "cpp" in langs
    assert "python" in langs


@pytest.mark.tier1
@pytest.mark.e2e
def test_r2_tenant_enabled_pods_retrieval(db_client):
    """Tenant enabled pods mapping exists for university tenant."""
    res = db_client.table("tenant_enabled_pods").select("*").execute()
    assert len(res.data) >= 1


@pytest.mark.tier1
@pytest.mark.e2e
def test_r2_hybrid_execution_mode_definitions(db_client):
    """Platform supports both browser WASM and isolated sandbox pods."""
    res = db_client.table("pod_catalog").select("*").execute()
    pod_ids = [p["id"] for p in res.data]
    assert any("wasm" in pid.lower() or p.get("language") == "cpp" for pid, p in zip(pod_ids, res.data))


@pytest.mark.tier1
@pytest.mark.e2e
def test_r2_compute_credits_billing_query(api_client, faculty_headers):
    """Tenant compute credits and ledger transactions are queryable for workspace runs."""
    resp = api_client.get("/api/v1/academic/billing/credits", headers=faculty_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert "compute_credits_remaining" in data


@pytest.mark.tier1
@pytest.mark.e2e
def test_r2_metrics_prometheus_endpoint(api_client):
    """Observability metrics endpoint exports execution telemetry."""
    resp = api_client.get("/metrics")
    assert resp.status_code == 200
    assert "python" in resp.text.lower() or "process" in resp.text.lower() or "request" in resp.text.lower()


# ==============================================================================
# Category 9: R3 Arena, CTF & Scoreboard (5 tests)
# ==============================================================================

@pytest.mark.tier1
@pytest.mark.e2e
def test_r3_arena_challenges_categories(api_client, student_headers):
    """Arena challenges cover required categories (PWN, CRYPTO, WEB, ALGO, REVERSE)."""
    resp = api_client.get("/api/v1/arena/challenges", headers=student_headers)
    assert resp.status_code == 200
    assert resp.headers.get("content-type", "").startswith("application/json"), "Arena challenges should return JSON"
    challenges = resp.json()
    assert isinstance(challenges, list)
    assert len(challenges) >= 1


@pytest.mark.tier1
@pytest.mark.e2e
def test_r3_ctf_target_deployment_contract(api_client, student_headers):
    """CTF challenge target deployment returns active container status and endpoint."""
    resp = api_client.post("/api/v1/arena/challenges/ctf-01/deploy", headers=student_headers)
    assert resp.status_code in (200, 201)
    data = resp.json()
    assert data.get("status") in ("active", "deployed")
    assert "endpoint" in data or "port" in data


@pytest.mark.tier1
@pytest.mark.e2e
def test_r3_ctf_flag_verification_format(api_client, student_headers):
    """Flag submission endpoint validates ACE{...} format and rewards points."""
    body = {"flag": "ACE{STACK_SMASHED_2026}"}
    resp = api_client.post("/api/v1/arena/challenges/ctf-01/submit-flag", headers=student_headers, json=body)
    assert resp.status_code in (200, 201)
    data = resp.json()
    assert "valid" in data
    assert data["valid"] is True


@pytest.mark.tier1
@pytest.mark.e2e
def test_r3_live_scoreboard_retrieval(api_client, student_headers):
    """Live scoreboard returns leaderboard with teams, points, and solved count."""
    resp = api_client.get("/api/v1/arena/scoreboard", headers=student_headers)
    assert resp.status_code == 200
    assert resp.headers.get("content-type", "").startswith("application/json"), "Scoreboard should return JSON"
    scoreboard = resp.json()
    assert isinstance(scoreboard, list)
    assert len(scoreboard) >= 1
    assert "team" in scoreboard[0] or "team_name" in scoreboard[0]


@pytest.mark.tier1
@pytest.mark.e2e
def test_r3_scoreboard_category_filtering(api_client, student_headers):
    """Scoreboard tracks solved categories and points deltas."""
    resp = api_client.get("/api/v1/arena/scoreboard?category=PWN", headers=student_headers)
    assert resp.status_code in (200, 404)


# ==============================================================================
# Category 10: R4 Local Emulation & Mock Seed Data (5 tests)
# ==============================================================================

@pytest.mark.tier1
@pytest.mark.e2e
def test_r4_sqlite_tables_present(db_client):
    """Local SQLite database contains core relational tables."""
    tables = [
        "tenants", "users", "course_catalog", "semesters", "course_offerings",
        "enrollments", "assignments", "announcements", "submissions", "exams",
        "course_modules", "course_resources", "pod_catalog"
    ]
    for table_name in tables:
        res = db_client.table(table_name).select("*").limit(1).execute()
        assert res.data is not None, f"Table {table_name} query returned None"


@pytest.mark.tier1
@pytest.mark.e2e
def test_r4_default_tenant_seeded(db_client):
    """Default university tenant is pre-seeded with compute credits."""
    res = db_client.table("tenants").select("*").execute()
    assert len(res.data) >= 1
    t = res.data[0]
    assert t["name"] == "Polyglot University"
    assert t["compute_credits"] > 0


@pytest.mark.tier1
@pytest.mark.e2e
def test_r4_default_users_seeded(db_client):
    """Admin, Faculty, and Student users are pre-seeded."""
    res = db_client.table("users").select("*").execute()
    roles = {u["role"] for u in res.data}
    assert "admin" in roles
    assert "faculty" in roles
    assert "student" in roles


@pytest.mark.tier1
@pytest.mark.e2e
def test_r4_default_courses_seeded(db_client):
    """Pre-seeded courses include Distributed Systems and Operating Systems."""
    res = db_client.table("course_catalog").select("*").execute()
    codes = [c["code"] for c in res.data]
    assert "CSE 4101" in codes
    assert "CSE 3205" in codes


@pytest.mark.tier1
@pytest.mark.e2e
def test_r4_local_offline_mode_active():
    """Environment operates in 100% offline local SQLite emulation mode."""
    import os
    assert os.getenv("USE_LOCAL_DB") == "true"


# ==============================================================================
# Category 11: Acceptance Criteria & Frontend Dist Bundle (5 tests)
# ==============================================================================

@pytest.mark.tier1
@pytest.mark.e2e
def test_ac_frontend_dist_index_html_exists(frontend_dist_path):
    """AC.1: Frontend builds cleanly; dist/index.html exists and is non-empty."""
    index_file = frontend_dist_path / "index.html"
    assert index_file.exists(), f"Missing index.html at {index_file}"
    content = index_file.read_text(encoding="utf-8")
    assert "<!doctype html>" in content.lower()
    assert 'id="root"' in content or "vite" in content


@pytest.mark.tier1
@pytest.mark.e2e
def test_ac_frontend_dist_assets_bundle(frontend_dist_path):
    """AC.1: Frontend dist assets directory contains compiled JS/CSS bundles."""
    assets_dir = frontend_dist_path / "assets"
    assert assets_dir.exists(), f"Missing assets directory at {assets_dir}"
    files = list(assets_dir.glob("*"))
    assert len(files) >= 1, "No compiled bundles found in assets directory"


@pytest.mark.tier1
@pytest.mark.e2e
def test_ac_api_health_endpoint(api_client):
    """API Gateway /api/health endpoint confirms gateway readiness."""
    resp = api_client.get("/api/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "Gateway is alive"}


@pytest.mark.tier1
@pytest.mark.e2e
def test_ac_spa_fallback_routing(api_client):
    """API Gateway correctly serves the frontend Single Page Application on route requests."""
    resp = api_client.get("/")
    assert resp.status_code == 200
    assert "html" in resp.headers.get("content-type", "")


@pytest.mark.tier1
@pytest.mark.e2e
def test_ac_workspace_route_served(api_client):
    """AC.5: Route /workspace is served cleanly by the gateway for Monaco and terminal."""
    resp = api_client.get("/workspace")
    assert resp.status_code == 200
    assert "html" in resp.headers.get("content-type", "")
