# Phase A — Testing Guide

Comprehensive test procedures for Phase A changes:
- **A1:** Real Auto-Grader Pipeline
- **A2:** Real WASM / Local Execution
- **A3:** JWT Authentication

---

## 1. Prerequisites

### Services
| Service | Location | Notes |
|---------|----------|-------|
| FastAPI Gateway | `http://127.0.0.1:8000` | `uvicorn src.main:app --reload --port 8000` |
| PostgreSQL | `localhost:5432` | Required for full integration tests |
| Redis | `localhost:6379` | Only needed for K8s execution path |
| g++ (GCC) | `PATH` | Needed for C++ grader + local executor tests |
| Python 3 | `PATH` | Needed for Python grader + local executor tests |

### Install Dependencies
```bash
cd src/api-gateway
pip install -r requirements.txt
pip install pytest httpx pytest-asyncio websockets
```

### Start the Gateway
```bash
cd src/api-gateway
uvicorn src.main:app --reload --port 8000
```

---

## 2. Unit Tests (No Server Required)

### 2.1 Auto-Grader Tests
**File:** `tests/test_grader_service.py`

Tests that `run_grader()` correctly compiles and runs C++/Python code against hidden test cases, returning real pass/fail results (not mock all-pass).

```bash
cd src/api-gateway
python -m pytest tests/test_grader_service.py -v
```

**Expected: 6 passed**

| Test | What it verifies |
|------|-----------------|
| `test_cpp_all_pass` | C++ code matching expected stdout passes all tests |
| `test_cpp_some_fail` | Wrong C++ output causes partial failure |
| `test_python_all_pass` | Python code matching expected stdout passes |
| `test_no_test_cases` | Empty test list = full marks |
| `test_empty_source_code_fails` | Broken code → 0 passed |
| `test_cpp_compile_error_returns_stderr` | Compile errors are captured |

### 2.2 Local Executor Tests
**File:** `tests/test_local_executor.py`

Tests that `execute_local()` compiles and runs code via subprocess on the server, replacing the old mock.

```bash
cd src/api-gateway
python -m pytest tests/test_local_executor.py -v
```

**Expected: 7 passed**

| Test | What it verifies |
|------|-----------------|
| `test_cpp_hello` | C++ compiles and runs, stdout captured |
| `test_cpp_with_stdin` | C++ reads stdin and produces correct output |
| `test_cpp_compile_error` | Invalid C++ returns non-zero exit + stderr |
| `test_python_hello` | Python code runs, stdout captured |
| `test_python_with_stdin` | Python reads stdin correctly |
| `test_execute_local_dispatches_correctly` | `execute_local()` routes to correct language handler |
| `test_execute_local_unsupported_language` | Unknown env_type returns error gracefully |

### 2.3 Auth Service Tests
**File:** `tests/test_auth_service.py`

Tests JWT token creation/validation and bcrypt password hashing.

```bash
cd src/api-gateway
python -m pytest tests/test_auth_service.py -v
```

**Expected: 3 passed**

| Test | What it verifies |
|------|-----------------|
| `test_hash_and_verify_password` | bcrypt hash + verify round-trip works |
| `test_create_and_decode_token` | JWT encode → decode returns correct claims |
| `test_invalid_token_returns_none` | Malformed JWT returns `None` (not crash) |

### 2.4 Run All Unit Tests
```bash
cd src/api-gateway
python -m pytest tests/ -v
```

**Expected: 19 passed**
```
tests/test_auth_service.py::TestAuthService::test_hash_and_verify_password PASSED
tests/test_auth_service.py::TestAuthService::test_create_and_decode_token PASSED
tests/test_auth_service.py::TestAuthService::test_invalid_token_returns_none PASSED
tests/test_grader_service.py::TestGraderService::test_cpp_all_pass PASSED
tests/test_grader_service.py::TestGraderService::test_cpp_some_fail PASSED
tests/test_grader_service.py::TestGraderService::test_python_all_pass PASSED
tests/test_grader_service.py::TestGraderService::test_no_test_cases PASSED
tests/test_grader_service.py::TestGraderService::test_empty_source_code_fails PASSED
tests/test_grader_service.py::TestGraderService::test_cpp_compile_error_returns_stderr PASSED
tests/test_local_executor.py::TestLocalExecutor::test_cpp_hello PASSED
tests/test_local_executor.py::TestLocalExecutor::test_cpp_with_stdin PASSED
tests/test_local_executor.py::TestLocalExecutor::test_cpp_compile_error PASSED
tests/test_local_executor.py::TestLocalExecutor::test_python_hello PASSED
tests/test_local_executor.py::TestLocalExecutor::test_python_with_stdin PASSED
tests/test_local_executor.py::TestLocalExecutor::test_execute_local_dispatches_correctly PASSED
tests/test_local_executor.py::TestLocalExecutor::test_execute_local_unsupported_language PASSED
tests/test_enrollment_use_case.py::test_successful_enrollment PASSED
tests/test_enrollment_use_case.py::test_fails_when_over_capacity PASSED
tests/test_enrollment_use_case.py::test_fails_duplicate_enrollment PASSED
```

---

## 3. Integration Tests (Server Required)

### 3.1 Auth — Register & Login

**Register a new user:**
```bash
curl -s -X POST http://127.0.0.1:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email": "testuser@test.edu", "password": "testpass123", "display_name": "Test User", "role": "student"}'
```
**Expected (201):** Returns `access_token`, `user_id`, `role`, `display_name`

**Login:**
```bash
curl -s -X POST http://127.0.0.1:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "testuser@test.edu", "password": "testpass123"}'
```
**Expected (200):** Returns same shape as register

**Wrong password (401):**
```bash
curl -s -X POST http://127.0.0.1:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "testuser@test.edu", "password": "wrongpass"}'
```
**Expected:** HTTP 401

**Duplicate email (409):**
```bash
curl -s -X POST http://127.0.0.1:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email": "testuser@test.edu", "password": "x", "display_name": "x", "role": "student"}'
```
**Expected:** HTTP 409

### 3.2 Auth — Bearer Token on Academic Endpoints

```bash
# Get token
TOKEN=$(curl -s -X POST http://127.0.0.1:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"rahim@buet.edu","password":"demo1234"}' | python -c "import sys,json; print(json.load(sys.stdin)['access_token'])")

# Call student endpoint with Bearer token
curl -s http://127.0.0.1:8000/api/v1/academic/student/courses \
  -H "Authorization: Bearer $TOKEN"
# Expected: 200 (courses list or empty [])

# Without auth (should fail)
curl -s http://127.0.0.1:8000/api/v1/academic/student/courses
# Expected: 401
```

### 3.3 Auth — X-User-ID Fallback

The old-style headers still work:
```bash
curl -s http://127.0.0.1:8000/api/v1/academic/student/courses \
  -H "X-User-ID: 00000000-0000-0000-0000-000000000101" \
  -H "X-User-Role: student"
# Expected: 200
```

### 3.4 Submission — Real Grading Verification

Submit correct code:
```bash
# Login as student
TOKEN=$(curl -s -X POST http://127.0.0.1:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"rahim@buet.edu","password":"demo1234"}' | python -c "import sys,json; print(json.load(sys.stdin)['access_token'])")

# Get first course and assignment
CID=$(curl -s http://127.0.0.1:8000/api/v1/academic/student/courses \
  -H "Authorization: Bearer $TOKEN" | python -c "import sys,json; c=json.load(sys.stdin); print(c[0]['course_offering_id'] if c else '')")
AID=$(curl -s "http://127.0.0.1:8000/api/v1/academic/student/courses/$CID/assignments" \
  -H "Authorization: Bearer $TOKEN" | python -c "import sys,json; a=json.load(sys.stdin); print(a[0]['id'] if a else '')")

# Submit correct code
curl -s -X POST "http://127.0.0.1:8000/api/v1/academic/student/assignments/$AID/submit" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"source_code":"#include <iostream>\nint main(){int x;std::cin>>x;std::cout<<x+1;}","language":"cpp-basic"}'
```
**Expected:** Real `tests_passed`, `tests_total`, `feedback` listing PASS/FAIL per test

Submit **wrong** code:
```bash
curl -s -X POST "http://127.0.0.1:8000/api/v1/academic/student/assignments/$AID/submit" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"source_code":"int main(){}","language":"cpp-basic"}'
```
**Expected:** `tests_passed` < `tests_total` (NOT all-pass)

### 3.5 WebSocket — Local Execution

Send a lightweight C++ payload:
```python
import asyncio, json, websockets

async def test():
    async with websockets.connect("ws://127.0.0.1:8000/ws/execute") as ws:
        await ws.send(json.dumps({
            "source_code": '#include <iostream>\nint main(){std::cout<<"LIGHTWEIGHT_OK";}',
            "env_type": "cpp-basic",
            "student_id": "00000000-0000-0000-0000-000000000101",
            "mode": "batch",
        }))
        async for msg in ws:
            data = json.loads(msg)
            print(data)
            if data.get("status") in ("completed", "error"):
                break

asyncio.run(test())
```
**Expected:** Status flow `executing` → `completed`, stdout contains `LIGHTWEIGHT_OK`, execution_time_ms > 0 (real execution, not mock 42ms)

Send a **heavy** payload:
```python
# Same as above but with #include <thread>
```
**Expected:** Status `queued` (routed to K8s, not local)

---

## 4. Manual Browser Tests

### 4.1 Login Flow
1. Open `http://127.0.0.1:8000/`
2. Click a demo preset (e.g. "Rahim Hossain")
3. If user doesn't exist → auto-registers; if exists → logs in
4. Verify redirect to correct dashboard
5. Click user pill → **Logout**
6. Switch to **Register** tab, create a new account
7. Verify login with new credentials

### 4.2 Student Workspace — C++ Execution
1. Open Student Workspace
2. Set language to **C++**
3. Write simple program: `#include <iostream> int main(){std::cout<<"ok";}`
4. Click **Run**
5. Verify output shows "ok" and exit code 0

### 4.3 Submission — Grading
1. Open Student Workspace → **Assignments** section
2. Submit code for an assignment
3. Verify feedback shows real PASS/FAIL per test case
4. Submit intentionally wrong code
5. Verify tests_passed < tests_total

---

## 5. Troubleshooting

| Symptom | Cause | Fix |
|---------|-------|-----|
| C++ tests fail `[WinError 6]` on Windows | Python 3.14 subprocess + pytest handle conflict | Added `startupinfo` + `CREATE_NO_WINDOW` — update `local_executor.py` and `grader_service.py` |
| `LtreeType` SQLite error | Dev DB is SQLite, but schema uses PostgreSQL LTree | Switch to PostgreSQL or comment out LTree columns for dev |
| JWT decode returns `None` | Wrong SECRET_KEY or expired token | Check `JWT_SECRET_KEY` env var matches between encode/decode |
| Login returns 500 | `hashed_password` column missing | Re-run `Base.metadata.create_all()` or run `alembic upgrade head` |
| Demo preset login fails | User not in DB + registration failed | Check server logs; try manual register first |
| WebSocket returns mock output | Old `execution_ws.py` cached | Restart uvicorn with `--reload`, clear `__pycache__` |

### Quick Verify Mocks Are Gone
```bash
# 1. No "WASM Local Execution Mock" in source
grep -r "WASM Local Execution Mock" src/api-gateway/src/ || echo "✅ Mock reference removed"

# 2. No "Mock" in grader feedback
grep -r "AutoGrader Mock" src/api-gateway/src/ || echo "✅ Mock grader removed"
```
If either grep returns results, the old mock code still exists.

---

## 6. Test Files Index

| File | Location | Purpose | Run Command |
|------|----------|---------|-------------|
| `test_grader_service.py` | `src/api-gateway/tests/` | Auto-grader logic (no server) | `pytest tests/test_grader_service.py -v` |
| `test_local_executor.py` | `src/api-gateway/tests/` | Local subprocess execution (no server) | `pytest tests/test_local_executor.py -v` |
| `test_auth_service.py` | `src/api-gateway/tests/` | JWT + bcrypt (no server) | `pytest tests/test_auth_service.py -v` |
| `test_enrollment_use_case.py` | `src/api-gateway/tests/` | Original enrollment tests (unchanged) | `pytest tests/test_enrollment_use_case.py -v` |
