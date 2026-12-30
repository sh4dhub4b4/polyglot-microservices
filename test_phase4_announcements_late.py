"""
Phase 4 — Announcements & Late Submission Test
Tests announcement CRUD and late submission auto-detection.
Usage: python test_phase4_announcements_late.py
"""

import requests, sys, json, datetime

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
r = requests.post(f"{BASE}/auth/register", json={
    "email": "prof_announce@test.com", "password": "test123",
    "display_name": "Prof Announce", "role": "faculty"
})
if r.status_code != 200 and "already" not in r.text:
    r = requests.post(f"{BASE}/auth/login", json={"email": "prof_announce@test.com", "password": "test123"})
faculty_token = r.json()["access_token"]
faculty_h = {"Authorization": f"Bearer {faculty_token}"}

r = requests.post(f"{BASE}/auth/register", json={
    "email": "student_announce@test.com", "password": "test123",
    "display_name": "Ann Student", "role": "student"
})
if r.status_code != 200 and "already" not in r.text:
    r = requests.post(f"{BASE}/auth/login", json={"email": "student_announce@test.com", "password": "test123"})
student_token = r.json()["access_token"]
student_id = r.json()["user_id"]
student_h = {"Authorization": f"Bearer {student_token}"}

# Create course
r = requests.post(f"{BASE}/academic/catalog", headers=faculty_h, json={"code": "CS601", "title": "Announce Test", "credits": 3})
cid = r.json()["id"]
r = requests.post(f"{BASE}/academic/semesters", headers=faculty_h, json={"name": "Ann Sem", "start_date": "2026-01-01", "end_date": "2026-12-31"})
sid = r.json()["id"]
r = requests.post(f"{BASE}/academic/teacher/courses", headers=faculty_h, json={"course_catalog_id": cid, "semester_id": sid, "section_number": "CS601-A", "max_capacity": 30})
oid = r.json()["id"]
requests.post(f"{BASE}/enrollments/", json={"student_id": student_id, "course_offering_id": oid})

# ─── ANNOUNCEMENTS ───
print("\n[Test 4.1] Post announcement...")
r = requests.post(f"{BASE}/academic/teacher/courses/{oid}/announcements", headers=faculty_h, json={
    "title": "Midterm Review",
    "body": "Review session this Friday at 3pm."
})
check("Post returns 201", r.status_code == 201, str(r.status_code))
ann_id = r.json()["id"]
check("Has id", "id" in r.json())

print("[Test 4.2] Teacher list announcements...")
r = requests.get(f"{BASE}/academic/teacher/courses/{oid}/announcements", headers=faculty_h)
check("List returns 200", r.status_code == 200)
anns = r.json()
check("Has announcement", len(anns) >= 1)
check("Title matches", any(a["title"] == "Midterm Review" for a in anns))

print("[Test 4.3] Student view announcements...")
r = requests.get(f"{BASE}/academic/student/courses/{oid}/announcements", headers=student_h)
check("Student sees announcements", r.status_code == 200)
check("Student sees the post", any(a["title"] == "Midterm Review" for a in r.json()))

print("[Test 4.4] Delete announcement...")
r = requests.delete(f"{BASE}/academic/teacher/announcements/{ann_id}", headers=faculty_h)
check("Delete returns 200", r.status_code == 200)
r = requests.get(f"{BASE}/academic/teacher/courses/{oid}/announcements", headers=faculty_h)
check("Deleted no longer visible", all(a["id"] != ann_id for a in r.json()))

# ─── LATE SUBMISSION ───
print("\n[Test 4.5] Late submission detection...")
past_date = (datetime.datetime.utcnow() - datetime.timedelta(days=7)).isoformat() + "Z"
r = requests.post(f"{BASE}/academic/teacher/assignments", headers=faculty_h, json={
    "course_offering_id": oid,
    "title": "Past Due Assignment",
    "max_marks": 100,
    "due_date": past_date,
    "hidden_test_cases": json.dumps([{"stdin": "5", "expected_stdout": "25"}]),
})
asst_id = r.json()["id"]

r = requests.post(f"{BASE}/academic/student/assignments/{asst_id}/submit",
    headers=student_h, json={"source_code": '#include <stdio.h>\nint main(){int x;scanf("%d",&x);printf("%d",x*x);}', "language": "cpp-basic"})
check("Late submit returns 201", r.status_code == 201, str(r.status_code))
sub = r.json()
check("Status is late", sub.get("status") == "late", str(sub.get("status")))
check("Still graded correctly", sub.get("tests_passed", 0) == sub.get("tests_total", 0))

print(f"\n{'='*40}")
print(f"Results: {OK} passed, {FAIL} failed out of {OK+FAIL}")
print(f"{'='*40}")
if FAIL > 0:
    sys.exit(1)
