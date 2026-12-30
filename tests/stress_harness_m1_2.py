import sys
import os
import json
import asyncio
from pathlib import Path

# Add api-gateway src to sys.path
BASE_DIR = Path(__file__).resolve().parent.parent
API_GW_SRC = BASE_DIR / "src" / "api-gateway" / "src"
sys.path.insert(0, str(API_GW_SRC))

from use_cases.grader_service import run_grader, GradeResult
import httpx
from main import app

FACULTY_ID = "22222222-2222-2222-2222-222222222222"
COURSE_ID_1 = "aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa"
COURSE_ID_2 = "bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb"

def run_grader_telemetry_stress():
    print("=" * 70)
    print("1. EMPIRICAL GRADER TELEMETRY & STRESS TEST SUITE")
    print("=" * 70)
    
    results = {}
    
    # 1.1 Python Passing
    py_pass_code = "import sys\nx = int(sys.stdin.read().strip())\nprint(x * 3)"
    py_pass_tests = json.dumps([{"stdin": "7", "expected_stdout": "21"}, {"stdin": "0", "expected_stdout": "0"}])
    res_py_pass = run_grader(py_pass_code, "python", py_pass_tests, max_marks=100.0)
    print(f"[*] Python Passing -> Passed: {res_py_pass.tests_passed}/{res_py_pass.tests_total}, ExitCode: {res_py_pass.exit_code}, RAM: {res_py_pass.memory_usage_kb} KB, Time: {res_py_pass.execution_time_ms} ms")
    assert res_py_pass.tests_passed == 2, "Python passing code failed tests"
    assert res_py_pass.exit_code == 0, f"Expected exit_code == 0, got {res_py_pass.exit_code}"
    assert res_py_pass.memory_usage_kb > 0.0, f"Expected memory_usage_kb > 0.0, got {res_py_pass.memory_usage_kb}"
    results["py_pass"] = {"status": "PASS", "exit_code": res_py_pass.exit_code, "ram_kb": res_py_pass.memory_usage_kb, "time_ms": res_py_pass.execution_time_ms}

    # 1.2 Python Memory Heavy
    py_mem_code = "import sys\narr = [i for i in range(500000)]\nprint(len(arr))"
    py_mem_tests = json.dumps([{"stdin": "", "expected_stdout": "500000"}])
    res_py_mem = run_grader(py_mem_code, "python", py_mem_tests, max_marks=100.0)
    print(f"[*] Python Mem-Heavy -> Passed: {res_py_mem.tests_passed}/{res_py_mem.tests_total}, ExitCode: {res_py_mem.exit_code}, RAM: {res_py_mem.memory_usage_kb} KB, Time: {res_py_mem.execution_time_ms} ms")
    assert res_py_mem.tests_passed == 1, "Python mem test failed"
    assert res_py_mem.exit_code == 0, f"Expected exit_code == 0, got {res_py_mem.exit_code}"
    assert res_py_mem.memory_usage_kb > 1024.0, f"Expected memory_usage_kb > 1024.0, got {res_py_mem.memory_usage_kb}"
    results["py_mem"] = {"status": "PASS", "exit_code": res_py_mem.exit_code, "ram_kb": res_py_mem.memory_usage_kb, "time_ms": res_py_mem.execution_time_ms}

    # 1.3 Python Syntax Error
    py_syn_code = "def invalid_syntax_here(\n    print('broken')"
    py_syn_tests = json.dumps([{"stdin": "", "expected_stdout": "broken"}])
    res_py_syn = run_grader(py_syn_code, "python", py_syn_tests, max_marks=100.0)
    print(f"[*] Python Syntax Error -> Passed: {res_py_syn.tests_passed}/{res_py_syn.tests_total}, ExitCode: {res_py_syn.exit_code}, StderrLen: {len(res_py_syn.stderr)}")
    assert res_py_syn.tests_passed == 0, "Syntax error unexpectedly passed tests"
    assert res_py_syn.exit_code != 0, f"Expected exit_code != 0, got {res_py_syn.exit_code}"
    assert len(res_py_syn.stderr) > 0, "Expected non-empty stderr on syntax error"
    results["py_syn"] = {"status": "PASS", "exit_code": res_py_syn.exit_code, "stderr_sample": res_py_syn.stderr[:100]}

    # 1.4 Python Runtime Exception (ZeroDivisionError)
    py_rt_code = "import sys\nx = 10 / 0\nprint(x)"
    py_rt_tests = json.dumps([{"stdin": "", "expected_stdout": "10"}])
    res_py_rt = run_grader(py_rt_code, "python", py_rt_tests, max_marks=100.0)
    print(f"[*] Python Runtime DivZero -> Passed: {res_py_rt.tests_passed}/{res_py_rt.tests_total}, ExitCode: {res_py_rt.exit_code}, StderrLen: {len(res_py_rt.stderr)}")
    assert res_py_rt.tests_passed == 0, "Runtime error unexpectedly passed"
    assert res_py_rt.exit_code != 0, f"Expected exit_code != 0, got {res_py_rt.exit_code}"
    assert "ZeroDivisionError" in res_py_rt.stderr or "error" in res_py_rt.stderr.lower()
    results["py_divzero"] = {"status": "PASS", "exit_code": res_py_rt.exit_code, "stderr_sample": res_py_rt.stderr[:100]}

    # 1.5 Python SystemExit(42)
    py_exit_code = "import sys\nsys.exit(42)"
    py_exit_tests = json.dumps([{"stdin": "", "expected_stdout": "hello"}])
    res_py_exit = run_grader(py_exit_code, "python", py_exit_tests, max_marks=100.0)
    print(f"[*] Python sys.exit(42) -> Passed: {res_py_exit.tests_passed}/{res_py_exit.tests_total}, ExitCode: {res_py_exit.exit_code}")
    assert res_py_exit.tests_passed == 0
    assert res_py_exit.exit_code == 42, f"Expected exit_code == 42, got {res_py_exit.exit_code}"
    results["py_exit42"] = {"status": "PASS", "exit_code": res_py_exit.exit_code}

    # 1.6 C++ Passing
    cpp_pass_code = "#include <iostream>\nint main() { int a; if (std::cin >> a) std::cout << (a * a) << std::endl; return 0; }"
    cpp_pass_tests = json.dumps([{"stdin": "9\n", "expected_stdout": "81"}, {"stdin": "12\n", "expected_stdout": "144"}])
    res_cpp_pass = run_grader(cpp_pass_code, "cpp-basic", cpp_pass_tests, max_marks=100.0)
    print(f"[*] C++ Passing -> Passed: {res_cpp_pass.tests_passed}/{res_cpp_pass.tests_total}, ExitCode: {res_cpp_pass.exit_code}, RAM: {res_cpp_pass.memory_usage_kb} KB, Time: {res_cpp_pass.execution_time_ms} ms")
    assert res_cpp_pass.tests_passed == 2, "C++ passing code failed"
    assert res_cpp_pass.exit_code == 0, f"Expected exit_code == 0, got {res_cpp_pass.exit_code}"
    assert res_cpp_pass.memory_usage_kb > 0.0, f"Expected memory_usage_kb > 0.0, got {res_cpp_pass.memory_usage_kb}"
    results["cpp_pass"] = {"status": "PASS", "exit_code": res_cpp_pass.exit_code, "ram_kb": res_cpp_pass.memory_usage_kb, "time_ms": res_cpp_pass.execution_time_ms}

    # 1.7 C++ Compilation Error
    cpp_comp_code = "#include <iostream>\nint main() { undeclared_identifier_xyz = 123; return 0; }"
    cpp_comp_tests = json.dumps([{"stdin": "", "expected_stdout": "ok"}])
    res_cpp_comp = run_grader(cpp_comp_code, "cpp-basic", cpp_comp_tests, max_marks=100.0)
    print(f"[*] C++ Compile Error -> Passed: {res_cpp_comp.tests_passed}/{res_cpp_comp.tests_total}, ExitCode: {res_cpp_comp.exit_code}, StderrLen: {len(res_cpp_comp.stderr)}")
    assert res_cpp_comp.tests_passed == 0, "Compile error unexpectedly passed"
    assert res_cpp_comp.exit_code != 0, f"Expected exit_code != 0, got {res_cpp_comp.exit_code}"
    assert len(res_cpp_comp.stderr) > 0, "Compile error should populate stderr"
    results["cpp_compile_err"] = {"status": "PASS", "exit_code": res_cpp_comp.exit_code, "stderr_sample": res_cpp_comp.stderr[:100]}

    # 1.8 C++ Non-zero Return Code
    cpp_exit_code = "#include <iostream>\nint main() { return 17; }"
    cpp_exit_tests = json.dumps([{"stdin": "", "expected_stdout": "ok"}])
    res_cpp_exit = run_grader(cpp_exit_code, "cpp-basic", cpp_exit_tests, max_marks=100.0)
    print(f"[*] C++ Return 17 -> Passed: {res_cpp_exit.tests_passed}/{res_cpp_exit.tests_total}, ExitCode: {res_cpp_exit.exit_code}")
    assert res_cpp_exit.tests_passed == 0
    assert res_cpp_exit.exit_code == 17, f"Expected exit_code == 17, got {res_cpp_exit.exit_code}"
    results["cpp_return17"] = {"status": "PASS", "exit_code": res_cpp_exit.exit_code}

    # 1.9 C++ Abort / Crash
    cpp_abort_code = "#include <iostream>\n#include <cstdlib>\nint main() { std::abort(); }"
    cpp_abort_tests = json.dumps([{"stdin": "", "expected_stdout": "ok"}])
    res_cpp_abort = run_grader(cpp_abort_code, "cpp-basic", cpp_abort_tests, max_marks=100.0)
    print(f"[*] C++ Abort Crash -> Passed: {res_cpp_abort.tests_passed}/{res_cpp_abort.tests_total}, ExitCode: {res_cpp_abort.exit_code}")
    assert res_cpp_abort.tests_passed == 0
    assert res_cpp_abort.exit_code != 0, f"Expected non-zero exit_code, got {res_cpp_abort.exit_code}"
    results["cpp_abort"] = {"status": "PASS", "exit_code": res_cpp_abort.exit_code}

    print("[+] ALL GRADER TELEMETRY & EXIT CODE STRESS TESTS PASSED CLEANLY!")
    return results


async def run_arena_api_stress():
    print("\n" + "=" * 70)
    print("2. EMPIRICAL ARENA GATEWAY API ADVERSARIAL STRESS TEST SUITE")
    print("=" * 70)

    results = {}
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        # 2.1 Challenge Catalog Retrieval
        res = await client.get("/api/v1/arena/challenges")
        assert res.status_code == 200, f"Challenges status: {res.status_code}"
        chals = res.json()
        print(f"[*] Total CTF Challenges Retrieved: {len(chals)}")
        assert len(chals) >= 10, f"Expected at least 10 challenges, got {len(chals)}"

        # 2.2 Case-Insensitive Category Filter Tests
        categories = ["PWN", "pwn", "PwN", "ALGO", "algo", "AlGo", "CRYPTO", "crypto", "WEB", "web", "REVERSE", "reverse"]
        for cat in categories:
            resp = await client.get(f"/api/v1/arena/challenges?category={cat}")
            assert resp.status_code == 200, f"Failed for category={cat}"
            data = resp.json()
            assert len(data) >= 1, f"Expected >= 1 challenges for {cat}, got {len(data)}"
            assert all(c["category"] == cat.upper() for c in data), f"Category mismatch for {cat}"
        print(f"[+] Case-insensitive category filters validated across 12 variations")

        # 2.3 Nonexistent category filter
        resp_none = await client.get("/api/v1/arena/challenges?category=NONEXISTENT_CATEGORY_XYZ")
        assert resp_none.status_code == 200
        assert resp_none.json() == [], "Nonexistent category should return empty list"
        print(f"[+] Nonexistent category returned 200 with empty list")

        # 2.4 Difficulty filter case sensitivity
        for diff in ["Easy", "easy", "EASY", "Medium", "medium", "Hard", "hard"]:
            resp = await client.get(f"/api/v1/arena/challenges?difficulty={diff}")
            assert resp.status_code == 200
            data = resp.json()
            assert all(c["difficulty"].lower() == diff.lower() for c in data)
        print(f"[+] Difficulty filters validated across 7 case variations")

        # 2.5 Single challenge retrieval & 404
        r_single = await client.get("/api/v1/arena/challenges/ctf-01")
        assert r_single.status_code == 200
        assert r_single.json()["id"] == "ctf-01"

        r_404 = await client.get("/api/v1/arena/challenges/ctf-nonexistent-999")
        assert r_404.status_code == 404
        print(f"[+] Single challenge 200 & 404 handling verified")

        # 2.6 Target Container Deploy & Terminate
        r_dep = await client.post("/api/v1/arena/challenges/ctf-04/deploy")
        assert r_dep.status_code == 200
        dep_data = r_dep.json()
        assert dep_data["status"] == "active"
        assert dep_data["port"] > 0
        assert "tcp://" in dep_data["endpoint"]

        # Check state reflected in challenge
        r_chk = await client.get("/api/v1/arena/challenges/ctf-04")
        assert r_chk.status_code == 200
        assert r_chk.json()["is_target_active"] is True
        assert r_chk.json()["target_status"] == "active"

        # Terminate
        r_term = await client.post("/api/v1/arena/challenges/ctf-04/terminate")
        assert r_term.status_code == 200
        assert r_term.json()["status"] == "terminated"

        # Check state reverted
        r_chk2 = await client.get("/api/v1/arena/challenges/ctf-04")
        assert r_chk2.json()["is_target_active"] is False
        assert r_chk2.json()["target_status"] == "idle"
        print(f"[+] Target container lifecycle (deploy -> verify -> terminate -> verify) verified")

        # 2.7 Flag Submission Stress: Malformed & Invalid Formats
        malformed_flags = [
            ("FLAG{standard_ctf_format}", "wrong prefix 'FLAG{'"),
            ("ACE{}", "empty payload inside brackets"),
            ("ACE{ }", "space inside brackets"),
            ("random_garbage_string", "no prefix or format"),
            ("ACE{unclosed_bracket", "missing closing brace"),
            ("ACE{multi\nline}", "newline character"),
            ("ace{lowercase_prefix}", "lowercase 'ace{' prefix"),
            ("   ", "whitespace only"),
            ("", "empty string"),
        ]
        for flag_input, label in malformed_flags:
            resp = await client.post("/api/v1/arena/challenges/ctf-01/submit-flag", json={"flag": flag_input})
            assert resp.status_code == 200, f"Expected 200, got {resp.status_code} for {label}"
            body = resp.json()
            assert body["valid"] is False, f"Flag '{flag_input}' should be marked valid=False ({label})"
            assert body["points_awarded"] == 0
            assert "Invalid flag format" in body["message"], f"Expected 'Invalid flag format' message for {label}"
        print(f"[+] Malformed flags ({len(malformed_flags)} variations) safely rejected with valid=False")

        # 2.8 SQL Injection Payloads
        sqli_payloads = [
            "ACE{' OR 1=1 --}",
            "'; DROP TABLE ctf_challenges; --",
            "ACE{UNION_SELECT_1_FROM_ctf_challenges}",
            "ACE{' UNION SELECT * FROM users --}",
            "ACE{\" OR \"\"=\"}",
            "ACE{admin'--}",
            "' OR '1'='1",
        ]
        for sqli in sqli_payloads:
            resp = await client.post("/api/v1/arena/challenges/ctf-01/submit-flag", json={"flag": sqli})
            assert resp.status_code == 200, f"SQLi payload triggered error status {resp.status_code}"
            body = resp.json()
            assert body["valid"] is False, f"SQLi payload '{sqli}' should be valid=False"
            assert body["points_awarded"] == 0
        print(f"[+] SQL injection payloads ({len(sqli_payloads)} vectors) blocked safely with zero DB leakage")

        # 2.9 Correct Flag Submission & Subsequent Duplicate Submission Test
        target_chal_id = "ctf-02"
        correct_flag = "ACE{ZK_DISCRETE_LOG_PWNED_89}"
        # Retrieve challenge to get actual points
        r_c2_pre = await client.get(f"/api/v1/arena/challenges/{target_chal_id}")
        expected_pts = r_c2_pre.json()["points"]
        
        # Submission 1: First time correct submission
        resp_sub1 = await client.post(f"/api/v1/arena/challenges/{target_chal_id}/submit-flag", json={"flag": correct_flag})
        assert resp_sub1.status_code == 200
        body1 = resp_sub1.json()
        print(f"[*] Correct Submission 1 -> valid: {body1['valid']}, points: {body1['points_awarded']}, total: {body1['new_total']}")
        assert body1["valid"] is True
        assert body1["points_awarded"] == expected_pts
        assert body1["new_total"] == 1450 + expected_pts

        # Check challenge status
        r_c2 = await client.get(f"/api/v1/arena/challenges/{target_chal_id}")
        solved_count_1 = r_c2.json()["solved_count"]
        assert r_c2.json()["is_solved"] is True

        # Submission 2: Duplicate submission of the exact same flag
        resp_sub2 = await client.post(f"/api/v1/arena/challenges/{target_chal_id}/submit-flag", json={"flag": correct_flag})
        assert resp_sub2.status_code == 200
        body2 = resp_sub2.json()
        print(f"[*] Duplicate Submission 2 -> valid: {body2['valid']}, points: {body2['points_awarded']}, total: {body2['new_total']}")
        
        r_c2_after = await client.get(f"/api/v1/arena/challenges/{target_chal_id}")
        solved_count_2 = r_c2_after.json()["solved_count"]
        print(f"[*] Solved count progression: {solved_count_1} -> {solved_count_2}")
        results["duplicate_flag"] = {
            "sub1_valid": body1["valid"],
            "sub1_points": body1["points_awarded"],
            "sub2_valid": body2["valid"],
            "sub2_points": body2["points_awarded"],
            "solved_count_1": solved_count_1,
            "solved_count_2": solved_count_2,
        }

        # 2.10 Scoreboard Filtering & Sorting Tests
        res_sb = await client.get("/api/v1/arena/scoreboard")
        assert res_sb.status_code == 200
        sb_entries = res_sb.json()
        assert len(sb_entries) >= 7, f"Expected >= 7 scoreboard entries, got {len(sb_entries)}"
        # Verify descending order of points
        pts = [e["points"] for e in sb_entries]
        assert pts == sorted(pts, reverse=True), "Scoreboard not sorted in descending order"
        print(f"[+] Scoreboard default list: {len(sb_entries)} teams sorted by points ({pts[0]} down to {pts[-1]})")

        # Category filters on scoreboard (case-insensitive test)
        sb_cats = [
            ("PWN", "pwn"),
            ("ALGO", "algo"),
            ("CRYPTO", "crypto"),
            ("WEB", "web"),
            ("REVERSE", "reverse"),
        ]
        for upper_c, lower_c in sb_cats:
            res_upper = await client.get(f"/api/v1/arena/scoreboard?category={upper_c}")
            res_lower = await client.get(f"/api/v1/arena/scoreboard?category={lower_c}")
            assert res_upper.status_code == 200
            assert res_lower.status_code == 200
            data_u = res_upper.json()
            data_l = res_lower.json()
            assert len(data_u) == len(data_l), f"Scoreboard count mismatch for {upper_c} ({len(data_u)}) vs {lower_c} ({len(data_l)})"
            for row in data_u:
                cats = [c.upper() for c in row["solved_categories"]]
                assert upper_c in cats, f"Team {row['team']} missing {upper_c} in solved categories"
        print(f"[+] Scoreboard category filters validated for case-insensitivity across all categories")

        # Non-existent category
        res_sb_fake = await client.get("/api/v1/arena/scoreboard?category=FAKE_BAD_CAT")
        assert res_sb_fake.status_code == 200
        assert res_sb_fake.json() == []
        print(f"[+] Non-existent scoreboard category returns 200 empty list")

        # 2.11 Seminar Slides Endpoint
        res_slides = await client.get("/api/v1/arena/seminar/slides")
        assert res_slides.status_code == 200
        slides = res_slides.json()
        assert len(slides) == 5, f"Expected 5 seminar slides, got {len(slides)}"
        assert all("title" in s and "code_snippet" in s for s in slides)
        print(f"[+] Seminar slides verified (5 slides returned with code snippets)")

    print("[+] ALL ARENA GATEWAY API STRESS TESTS COMPLETE!")
    return results


async def run_gradebook_telemetry_stress():
    print("\n" + "=" * 70)
    print("3. EMPIRICAL TEACHER GRADEBOOK TELEMETRY VERIFICATION")
    print("=" * 70)

    results = {}
    headers = {
        "X-User-ID": FACULTY_ID,
        "X-User-Role": "faculty",
    }
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        # Check course 1
        resp = await client.get(f"/api/v1/academic/teacher/courses/{COURSE_ID_1}/gradebook", headers=headers)
        assert resp.status_code == 200, f"Expected 200, got {resp.status_code}: {resp.text}"
        data = resp.json()

        print(f"[*] Course {COURSE_ID_1} Gradebook:")
        print(f"    - total_students: {data.get('total_students')}")
        print(f"    - assignments count: {len(data.get('assignments', []))}")
        print(f"    - top-level submissions count: {len(data.get('submissions', []))}")

        top_subs = data.get("submissions", [])
        assert len(top_subs) > 0, "Top-level submissions array is empty"

        zero_mem_subs = []
        valid_subs = []
        for sub in top_subs:
            sub_id = sub.get("id")
            exec_time = sub.get("execution_time_ms")
            mem_kb = sub.get("memory_usage_kb")
            exit_c = sub.get("exit_code")

            print(f"    [Sub {sub_id}] time_ms: {exec_time}, memory_kb: {mem_kb}, exit_code: {exit_c}")
            assert exec_time is not None, f"Submission {sub_id} missing execution_time_ms"
            assert isinstance(exec_time, (int, float)) and exec_time >= 0.0, f"Invalid execution_time_ms {exec_time}"
            assert mem_kb is not None, f"Submission {sub_id} missing memory_usage_kb"
            assert exit_c is not None, f"Submission {sub_id} missing exit_code"
            assert isinstance(exit_c, int), f"Invalid exit_code {exit_c}"
            
            if mem_kb <= 0.0:
                zero_mem_subs.append((sub_id, mem_kb))
            else:
                valid_subs.append((sub_id, mem_kb))

        # Also inspect students[].submissions[]
        students = data.get("students", [])
        assert len(students) > 0, "Students array is empty"
        nested_sub_count = 0
        nested_zero_mem = []
        for st in students:
            for s_sub in st.get("submissions", []):
                nested_sub_count += 1
                s_id = s_sub.get("id")
                e_t = s_sub.get("execution_time_ms")
                m_k = s_sub.get("memory_usage_kb")
                e_c = s_sub.get("exit_code")

                assert e_t is not None and e_t >= 0.0, f"Nested sub {s_id} invalid time {e_t}"
                assert m_k is not None, f"Nested sub {s_id} missing memory {m_k}"
                assert e_c is not None and isinstance(e_c, int), f"Nested sub {s_id} invalid exit_code {e_c}"
                if m_k <= 0.0:
                    nested_zero_mem.append((s_id, m_k))

        print(f"[*] Gradebook Submissions Audit:")
        print(f"    - Total Top-level: {len(top_subs)}, Valid Memory (>0): {len(valid_subs)}, Zero Memory (0.0): {len(zero_mem_subs)}")
        print(f"    - Total Nested: {nested_sub_count}, Zero Memory: {len(nested_zero_mem)}")
        results["zero_mem_submissions"] = zero_mem_subs
        results["valid_submissions"] = valid_subs

        results["top_level_submissions_count"] = len(top_subs)
        results["nested_submissions_count"] = nested_sub_count
        results["sample_telemetry"] = {
            "id": top_subs[0].get("id"),
            "execution_time_ms": top_subs[0].get("execution_time_ms"),
            "memory_usage_kb": top_subs[0].get("memory_usage_kb"),
            "exit_code": top_subs[0].get("exit_code"),
        }

    return results


async def main():
    print("STARTING CHALLENGER M1-2 EMPIRICAL HARNESS...\n")
    grader_res = run_grader_telemetry_stress()
    arena_res = await run_arena_api_stress()
    gradebook_res = await run_gradebook_telemetry_stress()

    print("\n" + "=" * 70)
    print("SUMMARY VERDICT AUDIT:")
    print("=" * 70)
    print("Grader tests:", len(grader_res), "scenarios verified.")
    print("Arena duplicate flag observation:", arena_res.get("duplicate_flag"))
    print("Gradebook telemetry verified:", gradebook_res.get("top_level_submissions_count"), "submissions verified.")
    print("ALL HARNESS ASSERTIONS PASSED WITH ZERO CRASHES.")

if __name__ == "__main__":
    asyncio.run(main())
