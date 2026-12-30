"""
Phase 3 — Gradebook & Analytics Test
Tests gradebook aggregation and analytics endpoints.
Usage: python test_phase3_gradebook.py
"""

import requests, sys, json

BASE = "http://localhost:8000/api/v1"
OK = 0
FAIL = 0

def check(label, condition, detail=""):
    global OK, FAIL
    if condition:
        OK += 1
        print(f"  PASS: {label}")
    else:
        FAIL += 1
        print(f"  FAIL: {label} — {detail}")

print("\n[Setup] Creating accounts...")
# Faculty
r = requests.post(f"{BASE}/auth/register", json={
    "email": "prof_gradebook@test.com",
    "password": "test123",
    "display_name": "Prof Gradebook",
    "role": "faculty"
})
if r.status_code != 200 and "already" not in r.text:
    r = requests.post(f"{BASE}/auth/login", json={"email": "prof_gradebook@test.com", "password": "test123"})
faculty_token = r.json()["access_token"]
faculty_id = r.json()["user_id"]
faculty_h = {"Authorization": f"Bearer {faculty_token}"}

# Student A
r = requests.post(f"{BASE}/auth/register", json={
    "email": "student_a_gb@test.com", "password": "test123",
    "display_name": "Alice", "role": "student"
})
if r.status_code != 200:
    r = requests.post(f"{BASE}/auth/login", json={"email": "student_a_gb@test.com", "password": "test123"})
student_a_token = r.json()["access_token"]
student_a_id = r.json()["user_id"]
student_a_h = {"Authorization": f"Bearer {student_a_token}"}

# Student B
r = requests.post(f"{BASE}/auth/register", json={
    "email": "student_b_gb@test.com", "password": "test123",
    "display_name": "Bob", "role": "student"
})
if r.status_code != 200:
    r = requests.post(f"{BASE}/auth/login", json={"email": "student_b_gb@test.com", "password": "test123"})
student_b_token = r.json()["access_token"]
student_b_id = r.json()["user_id"]
student_b_h = {"Authorization": f"Bearer {student_b_token}"}

# Create catalog + semester + course
r = requests.post(f"{BASE}/academic/catalog", headers=faculty_h, json={
    "code": "CS501", "title": "Gradebook Test Course", "credits": 3
})
catalog_id = r.json()["id"]

r = requests.post(f"{BASE}/academic/semesters", headers=faculty_h, json={
    "name": "GB Test Sem", "start_date": "2026-01-01", "end_date": "2026-12-31"
})
sem_id = r.json()["id"]

r = requests.post(f"{BASE}/academic/teacher/courses", headers=faculty_h, json={
    "course_catalog_id": catalog_id, "semester_id": sem_id,
    "section_number": "CS501-A", "max_capacity": 30
})
offering_id = r.json()["id"]

# Enroll both students
for sid in [student_a_id, student_b_id]:
    requests.post(f"{BASE}/enrollments/", json={"student_id": sid, "course_offering_id": offering_id})

# Create 2 assignments with test cases
tc = json.dumps([{"stdin": "5", "expected_stdout": "25"}])

r = requests.post(f"{BASE}/academic/teacher/assignments", headers=faculty_h, json={
    "course_offering_id": offering_id, "title": "Square", "max_marks": 50,
    "hidden_test_cases": tc
})
asst1_id = r.json()["id"]

r = requests.post(f"{BASE}/academic/teacher/assignments", headers=faculty_h, json={
    "course_offering_id": offering_id, "title": "Square Again", "max_marks": 50,
    "hidden_test_cases": tc
})
asst2_id = r.json()["id"]

# Student A submits both (full marks)
print("\n  Student A submits both assignments...")
code = '#include <stdio.h>\nint main() { int x; scanf("%d", &x); printf("%d", x*x); return 0; }'
for aid in [asst1_id, asst2_id]:
    r = requests.post(f"{BASE}/academic/student/assignments/{aid}/submit",
        headers=student_a_h, json={"source_code": code, "language": "cpp-basic"})
    print(f"    A: {r.json().get('status')} — {r.json().get('tests_passed')}/{r.json().get('tests_total')}")

# Student B submits only first
print("  Student B submits first assignment only...")
r = requests.post(f"{BASE}/academic/student/assignments/{asst1_id}/submit",
    headers=student_b_h, json={"source_code": code, "language": "cpp-basic"})
print(f"    B: {r.json().get('status')} — {r.json().get('tests_passed')}/{r.json().get('tests_total')}")

# --- Test gradebook ---
print("\n[Test] Gradebook endpoint...")
r = requests.get(f"{BASE}/academic/teacher/courses/{offering_id}/gradebook", headers=faculty_h)
check("Gradebook returns 200", r.status_code == 200)
gb = r.json()
check("Has total_students", gb.get("total_students") == 2)
check("Has students array", len(gb.get("students", [])) == 2)

alice = next(s for s in gb["students"] if s["student_name"] == "Alice")
bob = next(s for s in gb["students"] if s["student_name"] == "Bob")

check("Alice submitted 2", alice["submitted_count"] == 2)
check("Bob submitted 1", bob["submitted_count"] == 1)
check("Alice has 100% avg", alice["average_pct"] == 100.0)
check("Bob has 50% avg", bob["average_pct"] == 50.0)
check("Alice marks = 100", alice["marks_awarded"] == 100.0)
check("Bob marks = 50", bob["marks_awarded"] == 50.0)

# --- Test analytics ---
print("\n[Test] Analytics endpoint...")
r = requests.get(f"{BASE}/academic/teacher/courses/{offering_id}/analytics", headers=faculty_h)
check("Analytics returns 200", r.status_code == 200)
an = r.json()
check("Has average_score_pct", "average_score_pct" in an)
check("Has pass_rate_pct", "pass_rate_pct" in an)
check("Has grade_distribution", "grade_distribution" in an)
check("avg score ~75%", 70 <= an["average_score_pct"] <= 80)
check("pass rate = 100%", an["pass_rate_pct"] == 100.0)
print(f"  Distribution: {an['grade_distribution']}")

# Summary
print(f"\n{'='*40}")
print(f"Results: {OK} passed, {FAIL} failed out of {OK+FAIL}")
print(f"{'='*40}")
if FAIL > 0:
    sys.exit(1)
