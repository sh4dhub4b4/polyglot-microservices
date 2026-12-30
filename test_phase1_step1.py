"""
Phase 1 Step 1.1 — CourseCatalog CRUD Test
Requires: API gateway running at localhost:8000
Usage:    python test_phase1_step1.py
"""

import requests, json, sys, os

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

# 1. Register/login a faculty user
print("\n[Setup] Creating faculty account...")
r = requests.post(f"{BASE}/auth/register", json={
    "email": "test_faculty_catalog@test.com",
    "password": "test123",
    "display_name": "Test Faculty Catalog",
    "role": "faculty"
})
if r.status_code != 200 and "already" not in r.text:
    print(f"  Register status: {r.status_code} {r.text[:200]}")
    # Try login instead
    r = requests.post(f"{BASE}/auth/login", json={
        "email": "test_faculty_catalog@test.com",
        "password": "test123"
    })

if r.status_code != 200:
    print(f"  FATAL: Cannot get faculty token — {r.text[:200]}")
    sys.exit(1)

token = r.json()["access_token"]
headers = {"Authorization": f"Bearer {token}"}
print("  Token obtained.")

# 2. Create catalog entry
print("\n[Test] Create catalog entry...")
r = requests.post(f"{BASE}/academic/catalog", headers=headers, json={
    "code": "CS201",
    "title": "Data Structures",
    "description": "Introduction to data structures and algorithms.",
    "credits": 3,
    "prerequisites": ["CS101", "CS102"],
    "learning_outcomes": [
        "Analyze time complexity of algorithms",
        "Implement linked lists, trees, and graphs",
        "Apply sorting and searching algorithms"
    ],
    "syllabus": "Week 1-3: Arrays and Linked Lists\nWeek 4-6: Stacks and Queues\nWeek 7-9: Trees and Graphs\nWeek 10-12: Sorting and Searching"
})
check("Create catalog returns 201", r.status_code == 201, str(r.status_code))
data = r.json()
check("Response has id", "id" in data, str(data.keys()))
check("Response has code", data.get("code") == "CS201", str(data))
catalog_id = data["id"]
print(f"  Created catalog id: {catalog_id}")

# 3. List catalog
print("\n[Test] List catalog entries...")
r = requests.get(f"{BASE}/academic/catalog", headers=headers)
check("List returns 200", r.status_code == 200)
entries = r.json()
check("List contains our entry", any(e["code"] == "CS201" for e in entries))
check("Entry has prerequisites array", any(isinstance(e.get("prerequisites"), list) for e in entries))
check("Entry has learning_outcomes array", any(isinstance(e.get("learning_outcomes"), list) for e in entries))

# 4. Get single catalog entry
print("\n[Test] Get single catalog entry...")
r = requests.get(f"{BASE}/academic/catalog/{catalog_id}", headers=headers)
check("Get returns 200", r.status_code == 200)
entry = r.json()
check("Code matches", entry.get("code") == "CS201")
check("Title matches", entry.get("title") == "Data Structures")
check("Credits is 3", entry.get("credits") == 3)
check("Has prerequisites", len(entry.get("prerequisites", [])) == 2)
check("Has learning outcomes", len(entry.get("learning_outcomes", [])) == 3)
check("Has syllabus", entry.get("syllabus", "").startswith("Week"))

# 5. Update catalog entry
print("\n[Test] Update catalog entry...")
r = requests.patch(f"{BASE}/academic/catalog/{catalog_id}", headers=headers, json={
    "title": "Advanced Data Structures",
    "credits": 4
})
check("Update returns 200", r.status_code == 200, str(r.status_code))
r = requests.get(f"{BASE}/academic/catalog/{catalog_id}", headers=headers)
check("Title updated", r.json().get("title") == "Advanced Data Structures")
check("Credits updated", r.json().get("credits") == 4)
check("Code unchanged", r.json().get("code") == "CS201")

# 6. Delete catalog entry
print("\n[Test] Delete catalog entry...")
r = requests.delete(f"{BASE}/academic/catalog/{catalog_id}", headers=headers)
check("Delete returns 200", r.status_code == 200)
r = requests.get(f"{BASE}/academic/catalog/{catalog_id}", headers=headers)
check("Get after delete returns 404", r.status_code == 404)

# Cleanup: try to delete the test user's tenant (best-effort)
print("\n[Cleanup] Done.")

# Summary
print(f"\n{'='*40}")
print(f"Results: {OK} passed, {FAIL} failed out of {OK+FAIL}")
print(f"{'='*40}")
if FAIL > 0:
    sys.exit(1)
