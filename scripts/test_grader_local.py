import sys, json
sys.path.insert(0, 'src/api-gateway/src')
from use_cases.grader_service import run_grader

cpp_code = "#include <iostream>\nint main() {\n    int a, b;\n    if (std::cin >> a >> b) std::cout << (a + b) << std::endl;\n    return 0;\n}"
test_cases = json.dumps([{"stdin": "3 4\n", "expected_stdout": "7"}, {"stdin": "10 20\n", "expected_stdout": "30"}])
result = run_grader(cpp_code, "cpp-basic", test_cases, 100.0)
print(f"C++ Grader -> Passed: {result.tests_passed}/{result.tests_total}, Marks: {result.marks_awarded}, Time: {result.execution_time_ms:.1f}ms, Feedback: {result.grader_feedback}")

py_code = "import sys\nparts = sys.stdin.read().split()\nif len(parts) >= 2:\n    print(int(parts[0]) * int(parts[1]))"
test_cases_py = json.dumps([{"stdin": "6 7\n", "expected_stdout": "42"}])
res_py = run_grader(py_code, "python", test_cases_py, 50.0)
print(f"Python Grader -> Passed: {res_py.tests_passed}/{res_py.tests_total}, Marks: {res_py.marks_awarded}, Feedback: {res_py.grader_feedback}")
