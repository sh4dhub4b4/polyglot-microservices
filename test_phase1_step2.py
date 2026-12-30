"""
Phase 1 Step 1.2 — Semester CRUD Test
Requires: API gateway running at localhost:8000
Usage:    python test_phase1_step2.py
"""

import requests, json, sys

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

# 1. Get faculty token
print("\n[Setup] Logging in as faculty...")
r = requests.post(f"{BASE}/auth/login", json={
    "email": "test_faculty_catalog@test.com",
    "password": "test123"
})
if r.status_code != 200:
    print(f"  Registering new faculty...")
    r = requests.post(f"{BASE}/auth/register", json={
        "email": "test_faculty_sem@test.com",
        "password": "test123",
        "display_name": "Test Faculty Sem",
        "role": "faculty"
    })
token = r.json()["access_token"]
headers = {"Authorization": f"Bearer {token}"}
print("  Token obtained.")

# 2. Create semester
print("\n[Test] Create semester...")
r = requests.post(f"{BASE}/academic/semesters", headers=headers, json={
    "name": "Fall 2026",
    "start_date": "2026-09-01",
    "end_date": "2026-12-20"
})
check("Create returns 201", r.status_code == 201, str(r.status_code))
data = r.json()
check("Response has id", "id" in data)
check("Status is created", data.get("status") == "created")
check("Name matches", data.get("name") == "Fall 2026")
sem_id = data["id"]
print(f"  Created semester id: {sem_id}")

# 3. List semesters
print("\n[Test] List semesters...")
r = requests.get(f"{BASE}/academic/semesters", headers=headers)
check("List returns 200", r.status_code == 200)
sems = r.json()
check("List is array", isinstance(sems, list))
check("Contains our semester", any(s["name"] == "Fall 2026" for s in sems))
if sems:
    check("Has start_date", "start_date" in sems[0])
    check("Has end_date", "end_date" in sems[0])

# 4. Create another semester
print("\n[Test] Create Spring semester...")
r = requests.post(f"{BASE}/academic/semesters", headers=headers, json={
    "name": "Spring 2027",
    "start_date": "2027-01-15",
    "end_date": "2027-05-10"
})
check("Create Spring returns 201", r.status_code == 201)
sem2_id = r.json()["id"]
print(f"  Created semester id: {sem2_id}")

r = requests.get(f"{BASE}/academic/semesters", headers=headers)
check("List has 2+ semesters", len(r.json()) >= 2)

# 5. Create a course offering with real catalog + semester
print("\n[Test] Create course offering linked to catalog + semester...")
# First create a catalog entry
r = requests.post(f"{BASE}/academic/catalog", headers=headers, json={
    "code": "CS301",
    "title": "Algorithms",
    "credits": 3,
    "prerequisites": ["CS201"],
    "learning_outcomes": ["Design algorithms", "Analyze complexity"]
})
catalog_id = r.json()["id"]
check("Catalog entry created", r.status_code == 201)

# Now create a course offering
r = requests.post(f"{BASE}/academic/teacher/courses", headers=headers, json={
    "course_catalog_id": catalog_id,
    "semester_id": sem_id,
    "section_number": "CS301-A",
    "max_capacity": 30
})
check("Course offering created", r.status_code == 201, str(r.status_code) + ": " + r.text[:200])
offering_data = r.json()
check("Offering has id", "id" in offering_data)

# 6. Read back teacher courses and verify catalog info
print("\n[Test] Verify course listing includes catalog info...")
r = requests.get(f"{BASE}/academic/teacher/courses", headers=headers)
check("List teacher courses returns 200", r.status_code == 200)
courses = r.json()
matching = [c for c in courses if c.get("course_code") == "CS301"]
check("Course has course_code", len(matching) > 0)
if matching:
    check("Has course_title", matching[0].get("course_title") == "Algorithms")
    check("Has semester_name", matching[0].get("semester_name") == "Fall 2026")

# Summary
print(f"\n{'='*40}")
print(f"Results: {OK} passed, {FAIL} failed out of {OK+FAIL}")
print(f"{'='*40}")
if FAIL > 0:
    sys.exit(1)
