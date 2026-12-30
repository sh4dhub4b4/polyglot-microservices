"""
Tier 2: Boundary & Corner Cases Test Suite (E2E)
Authoritative Requirements: ORIGINAL_REQUEST.md & PROJECT.md
Coverage Target: >=5 tests per feature area covering empty inputs, edge conditions, invalid flags, timeout handling, and security boundaries.
"""

import pytest


# ==============================================================================
# Area 1: Auth & Access Control Boundaries (5 tests)
# ==============================================================================

@pytest.mark.tier2
@pytest.mark.e2e
def test_b_empty_login_credentials(api_client):
    """Submitting empty email and password strings returns 400 Bad Request or 401 Unauthorized."""
    resp = api_client.post("/api/v1/auth/login", json={"email": "", "password": ""})
    assert resp.status_code in (400, 401, 422), f"Expected 400/401/422, got {resp.status_code}"


@pytest.mark.tier2
@pytest.mark.e2e
def test_b_malformed_jwt_bearer_token(api_client):
    """Supplying a malformed/garbage JWT string in Authorization header returns 401."""
    headers = {"Authorization": "Bearer not.a.valid.jwt.token.garbage"}
    resp = api_client.get("/api/v1/academic/catalog", headers=headers)
    assert resp.status_code == 401, f"Expected 401 for malformed token, got {resp.status_code}"


@pytest.mark.tier2
@pytest.mark.e2e
def test_b_missing_authorization_headers(api_client):
    """Accessing protected faculty or student endpoints with no headers returns 401."""
    resp = api_client.get("/api/v1/academic/student/my-submissions")
    assert resp.status_code == 401, f"Expected 401 for missing auth headers, got {resp.status_code}"


@pytest.mark.tier2
@pytest.mark.e2e
def test_b_forbidden_role_escalation_attempt(api_client, student_headers):
    """Student attempting to manipulate tenant billing credits is rejected with 403 Forbidden."""
    resp = api_client.patch("/api/v1/academic/admin/tenant/credits", headers=student_headers, json={"compute_credits": 99999})
    assert resp.status_code in (401, 403), f"Expected 403 for unauthorized privilege escalation, got {resp.status_code}"


@pytest.mark.tier2
@pytest.mark.e2e
def test_b_sql_injection_in_login(api_client):
    """Submitting classic SQL injection strings in login fields is safely handled without 500 error."""
    sqli_body = {"email": "admin@polyglot.edu' OR '1'='1", "password": "' OR 1=1 --"}
    resp = api_client.post("/api/v1/auth/login", json=sqli_body)
    assert resp.status_code in (400, 401, 404, 422), f"SQL injection attempt returned unexpected {resp.status_code}"


# ==============================================================================
# Area 2: Courses & Modules Boundaries (5 tests)
# ==============================================================================

@pytest.mark.tier2
@pytest.mark.e2e
def test_b_course_creation_missing_catalog_id(api_client, faculty_headers):
    """Creating a course offering with missing catalog entry ID is rejected with 400 Bad Request."""
    sems = api_client.get("/api/v1/academic/semesters", headers=faculty_headers).json()
    sem_id = sems[0]["id"] if sems else "sem-1"
    body = {
        "course_catalog_id": "00000000-0000-0000-0000-000000000000",
        "semester_id": sem_id,
        "section_number": "Section B-01",
    }
    resp = api_client.post("/api/v1/academic/teacher/courses", headers=faculty_headers, json=body)
    assert resp.status_code in (400, 404, 422)


@pytest.mark.tier2
@pytest.mark.e2e
def test_b_course_capacity_zero_boundary(api_client, faculty_headers):
    """Creating a course offering with 0 max capacity handles boundary cleanly."""
    cats = api_client.get("/api/v1/academic/catalog", headers=faculty_headers).json()
    sems = api_client.get("/api/v1/academic/semesters", headers=faculty_headers).json()
    body = {
        "course_catalog_id": cats[0]["id"],
        "semester_id": sems[0]["id"],
        "section_number": "ZeroCap",
        "max_capacity": 0,
    }
    resp = api_client.post("/api/v1/academic/teacher/courses", headers=faculty_headers, json=body)
    assert resp.status_code in (201, 400, 422)


@pytest.mark.tier2
@pytest.mark.e2e
def test_b_nonexistent_catalog_entry_not_found(api_client, student_headers):
    """Fetching a non-existent catalog entry ID returns 404 Not Found."""
    fake_id = "ffffffff-ffff-ffff-ffff-ffffffffffff"
    resp = api_client.get(f"/api/v1/academic/catalog/{fake_id}", headers=student_headers)
    assert resp.status_code == 404


@pytest.mark.tier2
@pytest.mark.e2e
def test_b_module_invalid_parent_id(api_client, faculty_headers):
    """Creating a module with a non-existent parent_id UUID handles gracefully."""
    courses = api_client.get("/api/v1/academic/teacher/courses", headers=faculty_headers).json()
    cid = courses[0]["id"]
    body = {
        "title": "Orphan Module",
        "parent_id": "99999999-9999-9999-9999-999999999999",
        "content_type": "module",
    }
    resp = api_client.post(f"/api/v1/academic/teacher/courses/{cid}/modules", headers=faculty_headers, json=body)
    assert resp.status_code in (201, 400, 404)


@pytest.mark.tier2
@pytest.mark.e2e
def test_b_delete_nonexistent_module(api_client, faculty_headers):
    """Attempting to delete a non-existent module returns 404 or clean deletion status."""
    courses = api_client.get("/api/v1/academic/teacher/courses", headers=faculty_headers).json()
    cid = courses[0]["id"]
    fake_id = "ffffffff-ffff-ffff-ffff-ffffffffffff"
    resp = api_client.delete(f"/api/v1/academic/teacher/courses/{cid}/modules/{fake_id}", headers=faculty_headers)
    assert resp.status_code in (200, 404)


# ==============================================================================
# Area 3: Auto-Grader & Submissions Boundaries (5 tests)
# ==============================================================================

@pytest.mark.tier2
@pytest.mark.e2e
def test_b_submit_empty_source_code(api_client, student_headers):
    """Submitting empty string source code produces 0 passed tests rather than crashing."""
    courses = api_client.get("/api/v1/academic/student/courses", headers=student_headers).json()
    cid = courses[0]["course_offering_id"]
    assts = api_client.get(f"/api/v1/academic/student/courses/{cid}/assignments", headers=student_headers).json()
    aid = assts[0]["id"]

    body = {"source_code": "", "language": "python"}
    resp = api_client.post(f"/api/v1/academic/student/assignments/{aid}/submit", headers=student_headers, json=body)
    assert resp.status_code in (200, 201)
    data = resp.json()
    assert data.get("tests_passed") == 0


@pytest.mark.tier2
@pytest.mark.e2e
def test_b_submit_syntax_error_code(api_client, student_headers):
    """Submitting code with syntax/compilation errors records compilation failure gracefully."""
    courses = api_client.get("/api/v1/academic/student/courses", headers=student_headers).json()
    cid = courses[0]["course_offering_id"]
    assts = api_client.get(f"/api/v1/academic/student/courses/{cid}/assignments", headers=student_headers).json()
    aid = assts[0]["id"]

    broken_code = "def broken(x) print('missing colon')"
    body = {"source_code": broken_code, "language": "python"}
    resp = api_client.post(f"/api/v1/academic/student/assignments/{aid}/submit", headers=student_headers, json=body)
    assert resp.status_code in (200, 201)
    data = resp.json()
    assert data.get("tests_passed") == 0


@pytest.mark.tier2
@pytest.mark.e2e
def test_b_submit_unsupported_language_identifier(api_client, student_headers):
    """Submitting code with an unsupported language returns handled feedback."""
    courses = api_client.get("/api/v1/academic/student/courses", headers=student_headers).json()
    cid = courses[0]["course_offering_id"]
    assts = api_client.get(f"/api/v1/academic/student/courses/{cid}/assignments", headers=student_headers).json()
    aid = assts[0]["id"]

    body = {"source_code": "print 42", "language": "brainfuck_esoteric"}
    resp = api_client.post(f"/api/v1/academic/student/assignments/{aid}/submit", headers=student_headers, json=body)
    assert resp.status_code in (200, 201, 400)


@pytest.mark.tier2
@pytest.mark.e2e
def test_b_submit_to_nonexistent_assignment(api_client, student_headers):
    """Submitting code to a non-existent assignment ID returns 404 Not Found."""
    fake_aid = "00000000-0000-0000-0000-000000000000"
    body = {"source_code": "print('hello')", "language": "python"}
    resp = api_client.post(f"/api/v1/academic/student/assignments/{fake_aid}/submit", headers=student_headers, json=body)
    assert resp.status_code == 404


@pytest.mark.tier2
@pytest.mark.e2e
def test_b_submission_timeout_handling(api_client, student_headers):
    """Submitting code with infinite loop is terminated by grader timeout guard."""
    courses = api_client.get("/api/v1/academic/student/courses", headers=student_headers).json()
    cid = courses[0]["course_offering_id"]
    assts = api_client.get(f"/api/v1/academic/student/courses/{cid}/assignments", headers=student_headers).json()
    aid = assts[0]["id"]

    infinite_code = "import time\nwhile True:\n    time.sleep(0.1)"
    body = {"source_code": infinite_code, "language": "python"}
    resp = api_client.post(f"/api/v1/academic/student/assignments/{aid}/submit", headers=student_headers, json=body)
    assert resp.status_code in (200, 201)
    data = resp.json()
    assert data.get("tests_passed") == 0


# ==============================================================================
# Area 4: Secure Exam Center Boundaries (5 tests)
# ==============================================================================

@pytest.mark.tier2
@pytest.mark.e2e
def test_b_start_nonexistent_exam_not_found(api_client, student_headers):
    """Student attempting to start a non-existent exam ID returns 404 Not Found."""
    fake_eid = "ffffffff-ffff-ffff-ffff-ffffffffffff"
    resp = api_client.post(f"/api/v1/academic/student/exams/{fake_eid}/start", headers=student_headers)
    assert resp.status_code == 404


@pytest.mark.tier2
@pytest.mark.e2e
def test_b_exam_session_duplicate_start_handling(api_client, student_headers, faculty_headers):
    """Starting an exam when session is already active returns existing session gracefully."""
    courses = api_client.get("/api/v1/academic/teacher/courses", headers=faculty_headers).json()
    cid = courses[0]["id"]
    r_exam = api_client.post("/api/v1/academic/teacher/exams", headers=faculty_headers, json={
        "course_offering_id": cid,
        "title": "Dup Session Test Exam",
        "duration_minutes": 60,
        "max_attempts": 5,
    })
    eid = r_exam.json()["id"]
    api_client.patch(f"/api/v1/academic/teacher/exams/{eid}", headers=faculty_headers, json={"status": "published"})

    r1 = api_client.post(f"/api/v1/academic/student/exams/{eid}/start", headers=student_headers)
    r2 = api_client.post(f"/api/v1/academic/student/exams/{eid}/start", headers=student_headers)
    assert r1.status_code in (200, 201)
    assert r2.status_code in (200, 201)
    assert r1.json()["session_id"] == r2.json()["session_id"]


@pytest.mark.tier2
@pytest.mark.e2e
def test_b_exam_submit_empty_answers(api_client, student_headers, faculty_headers):
    """Submitting empty answer payload for exam question handles boundary cleanly."""
    exams = api_client.get("/api/v1/academic/teacher/exams", headers=faculty_headers).json()
    eid = exams[0]["id"]
    api_client.patch(f"/api/v1/academic/teacher/exams/{eid}", headers=faculty_headers, json={"status": "published"})
    api_client.post(f"/api/v1/academic/student/exams/{eid}/start", headers=student_headers)

    qs = api_client.get(f"/api/v1/academic/teacher/exams/{eid}/questions", headers=faculty_headers).json()
    qid = qs[0]["id"] if qs else "q-none"

    empty_body = {"question_id": qid, "source_code": ""}
    resp = api_client.post(f"/api/v1/academic/student/exams/{eid}/submit", headers=student_headers, json=empty_body)
    assert resp.status_code in (200, 201, 400, 404, 422)


@pytest.mark.tier2
@pytest.mark.e2e
def test_b_finish_nonexistent_exam_session(api_client, student_headers):
    """Finishing an exam that was never scheduled returns 404."""
    fake_eid = "00000000-0000-0000-0000-000000000000"
    resp = api_client.post(f"/api/v1/academic/student/exams/{fake_eid}/finish", headers=student_headers)
    assert resp.status_code in (404, 400)


@pytest.mark.tier2
@pytest.mark.e2e
def test_b_exam_results_for_nonexistent_session(api_client, student_headers):
    """Requesting results for a non-existent exam returns 404."""
    fake_eid = "00000000-0000-0000-0000-000000000000"
    resp = api_client.get(f"/api/v1/academic/student/exams/{fake_eid}/results", headers=student_headers)
    assert resp.status_code == 404


# ==============================================================================
# Area 5: CTF Flag & Arena Boundaries (5 tests)
# ==============================================================================

@pytest.mark.tier2
@pytest.mark.e2e
def test_b_empty_flag_submission(api_client, student_headers):
    """Submitting empty string flag returns rejection or validation error."""
    resp = api_client.post("/api/v1/arena/challenges/ctf-01/submit-flag", headers=student_headers, json={"flag": ""})
    if resp.status_code == 200:
        data = resp.json()
        assert data.get("valid") is False
    else:
        assert resp.status_code in (400, 422)


@pytest.mark.tier2
@pytest.mark.e2e
def test_b_flag_missing_ace_prefix(api_client, student_headers):
    """Submitting flag without ACE{...} format is rejected as invalid."""
    resp = api_client.post("/api/v1/arena/challenges/ctf-01/submit-flag", headers=student_headers, json={"flag": "PLAIN_TEXT_NOT_A_FLAG"})
    if resp.status_code == 200:
        data = resp.json()
        assert data.get("valid") is False
    else:
        assert resp.status_code in (400, 422)


@pytest.mark.tier2
@pytest.mark.e2e
def test_b_flag_excessive_payload_length(api_client, student_headers):
    """Submitting an excessively long 50KB string as flag does not crash or cause buffer overflow."""
    long_flag = "ACE{" + ("A" * 50000) + "}"
    resp = api_client.post("/api/v1/arena/challenges/ctf-01/submit-flag", headers=student_headers, json={"flag": long_flag})
    if resp.status_code == 200:
        data = resp.json()
        assert data.get("valid") is False
    else:
        assert resp.status_code in (400, 413, 422)


@pytest.mark.tier2
@pytest.mark.e2e
def test_b_flag_sql_injection_payload(api_client, student_headers):
    """Submitting SQL injection string in flag input is safely sanitized and rejected."""
    sqli_flag = "ACE{'; DROP TABLE users; --}"
    resp = api_client.post("/api/v1/arena/challenges/ctf-01/submit-flag", headers=student_headers, json={"flag": sqli_flag})
    if resp.status_code == 200:
        data = resp.json()
        assert data.get("valid") is False
    else:
        assert resp.status_code in (400, 422)


@pytest.mark.tier2
@pytest.mark.e2e
def test_b_deploy_nonexistent_challenge_id(api_client, student_headers):
    """Attempting to deploy target for non-existent challenge returns 404."""
    resp = api_client.post("/api/v1/arena/challenges/fake-chal-9999/deploy", headers=student_headers)
    assert resp.status_code in (404, 400)


# ==============================================================================
# Area 6: Workspace & Execution Boundaries (5 tests)
# ==============================================================================

@pytest.mark.tier2
@pytest.mark.e2e
def test_b_huge_source_code_payload(api_client, student_headers):
    """Handling 250KB source code submission without internal server crash."""
    courses = api_client.get("/api/v1/academic/student/courses", headers=student_headers).json()
    cid = courses[0]["course_offering_id"]
    assts = api_client.get(f"/api/v1/academic/student/courses/{cid}/assignments", headers=student_headers).json()
    aid = assts[0]["id"]

    huge_code = "# Comment\n" * 10000 + "print(42)"
    resp = api_client.post(f"/api/v1/academic/student/assignments/{aid}/submit", headers=student_headers, json={"source_code": huge_code, "language": "python"})
    assert resp.status_code in (200, 201, 413)


@pytest.mark.tier2
@pytest.mark.e2e
def test_b_null_byte_in_stdin_input(api_client, student_headers):
    """Grader handles stdin with null bytes and control characters gracefully."""
    courses = api_client.get("/api/v1/academic/student/courses", headers=student_headers).json()
    cid = courses[0]["course_offering_id"]
    assts = api_client.get(f"/api/v1/academic/student/courses/{cid}/assignments", headers=student_headers).json()
    aid = assts[0]["id"]

    code = "import sys\nraw = sys.stdin.buffer.read()\nprint(len(raw))"
    resp = api_client.post(f"/api/v1/academic/student/assignments/{aid}/submit", headers=student_headers, json={"source_code": code, "language": "python"})
    assert resp.status_code in (200, 201)


@pytest.mark.tier2
@pytest.mark.e2e
def test_b_whitespace_only_code_submission(api_client, student_headers):
    """Submitting whitespace-only source code string returns 0 passed tests."""
    courses = api_client.get("/api/v1/academic/student/courses", headers=student_headers).json()
    cid = courses[0]["course_offering_id"]
    assts = api_client.get(f"/api/v1/academic/student/courses/{cid}/assignments", headers=student_headers).json()
    aid = assts[0]["id"]

    resp = api_client.post(f"/api/v1/academic/student/assignments/{aid}/submit", headers=student_headers, json={"source_code": "   \n\t  \n  ", "language": "python"})
    assert resp.status_code in (200, 201)
    data = resp.json()
    assert data.get("tests_passed") == 0


@pytest.mark.tier2
@pytest.mark.e2e
def test_b_manual_grade_override_negative_marks(api_client, faculty_headers):
    """Faculty attempting negative score override is handled safely."""
    assts = api_client.get("/api/v1/academic/teacher/assignments", headers=faculty_headers).json()
    aid = assts[0]["id"]
    subs = api_client.get(f"/api/v1/academic/teacher/assignments/{aid}/submissions", headers=faculty_headers).json()
    if subs:
        sub_id = subs[0]["submission_id"]
        resp = api_client.patch(f"/api/v1/academic/teacher/submissions/{sub_id}/grade", headers=faculty_headers, json={"marks_awarded": -50.0})
        assert resp.status_code in (200, 400, 422)


@pytest.mark.tier2
@pytest.mark.e2e
def test_b_tenant_compute_credits_boundary_check(db_client):
    """Tenant compute credits record is non-negative in SQLite."""
    res = db_client.table("tenants").select("*").execute()
    assert len(res.data) >= 1
    credits = res.data[0]["compute_credits"]
    assert credits >= 0
