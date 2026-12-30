"""
Phase 5 — UniAdmin Portal Test
Tests credit allocation, force-WASM toggle, and burn-rate.
Usage: python test_phase5_admin.py
"""

import requests, sys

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

print("\n[Setup] Creating admin account...")
r = requests.post(f"{BASE}/auth/register", json={
    "email": "admin_uni@test.com", "password": "test123",
    "display_name": "Uni Admin", "role": "admin"
})
if r.status_code != 200 and "already" not in r.text:
    r = requests.post(f"{BASE}/auth/login", json={"email": "admin_uni@test.com", "password": "test123"})
if r.status_code != 200:
    print(f"FATAL: {r.text[:200]}")
    sys.exit(1)

token = r.json()["access_token"]
headers = {"Authorization": f"Bearer {token}"}
admin_tenant_id = r.json()["tenant_id"]
print(f"  Admin tenant: {admin_tenant_id}")

# Also create a faculty user to test access control
r = requests.post(f"{BASE}/auth/register", json={
    "email": "faculty_not_admin@test.com", "password": "test123",
    "display_name": "Not Admin", "role": "faculty"
})
if r.status_code != 200:
    r = requests.post(f"{BASE}/auth/login", json={"email": "faculty_not_admin@test.com", "password": "test123"})
faculty_token = r.json()["access_token"]
faculty_headers = {"Authorization": f"Bearer {faculty_token}"}

# ─── Test 5.1: Credit allocation ───
print("\n[Test 5.1] Allocate credits...")
r = requests.patch(f"{BASE}/academic/admin/tenant/credits", headers=headers, json={"credits": 5000})
check("Allocate returns 200", r.status_code == 200, str(r.status_code))
data = r.json()
check("Credits set to 5000", data.get("compute_credits") == 5000, str(data))

# Verify via billing endpoint
r = requests.get(f"{BASE}/academic/billing/credits", headers=headers)
check("Billing reflects 5000", r.json().get("compute_credits_remaining") == 5000)

# ─── Test 5.2: Force-WASM toggle ───
print("\n[Test 5.2] Toggle force-WASM...")
r = requests.post(f"{BASE}/academic/admin/tenant/force-wasm", headers=headers, json={"enabled": True})
check("Toggle returns 200", r.status_code == 200)
check("force_wasm is True", r.json().get("force_wasm") is True, str(r.json()))

r = requests.post(f"{BASE}/academic/admin/tenant/force-wasm", headers=headers, json={"enabled": False})
check("Toggle off returns 200", r.status_code == 200)
check("force_wasm is False", r.json().get("force_wasm") is False)

# ─── Test 5.3: Burn-rate ───
print("\n[Test 5.3] Burn-rate endpoint...")
r = requests.get(f"{BASE}/academic/admin/tenant/burn-rate", headers=headers)
check("Burn-rate returns 200", r.status_code == 200)
br = r.json()
check("Has total_credits", "total_credits" in br)
check("Has total_spent", "total_spent" in br)
check("Has total_executions", "total_executions" in br)
print(f"  Burn rate: {br}")

# ─── Test 5.4: Access control ───
print("\n[Test 5.4] Access control — faculty cannot use admin endpoints...")
r = requests.patch(f"{BASE}/academic/admin/tenant/credits", headers=faculty_headers, json={"credits": 999})
check("Faculty gets 403 on credits", r.status_code == 403)

r = requests.post(f"{BASE}/academic/admin/tenant/force-wasm", headers=faculty_headers, json={"enabled": True})
check("Faculty gets 403 on force-wasm", r.status_code == 403)

r = requests.get(f"{BASE}/academic/admin/tenant/burn-rate", headers=faculty_headers)
check("Faculty gets 403 on burn-rate", r.status_code == 403)

# Summary
print(f"\n{'='*40}")
print(f"Results: {OK} passed, {FAIL} failed out of {OK+FAIL}")
print(f"{'='*40}")
if FAIL > 0:
    sys.exit(1)
