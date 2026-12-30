"""
Phase 2 — Multi-Language Auto-Grader Test
Tests Java, Go, Rust, Node.js, C# grading via the submission API.
Usage: python test_phase2_languages.py
"""

import requests, sys

BASE = "http://localhost:8000/api/v1"
OK = 0
FAIL = 0
SKIP = 0

def check(label, condition, detail=""):
    global OK, FAIL
    if condition:
        OK += 1
        print(f"  PASS: {label}")
    else:
        FAIL += 1
        print(f"  FAIL: {label} — {detail}")

def lang_check(label, result):
    global OK, FAIL, SKIP
    status = result.get("status", "")
    detail = result.get("feedback", [])
    if "SKIP" in str(detail) or any("SKIP" in str(f) for f in detail):
        SKIP += 1
        print(f"  SKIP: {label} — runtime/compiler not available")
    elif result.get("tests_passed", 0) == result.get("tests_total", 0) and result.get("tests_total", 0) > 0:
        OK += 1
        print(f"  PASS: {label} — {result.get('tests_passed')}/{result.get('tests_total')} passed")
    else:
        FAIL += 1
        print(f"  FAIL: {label} — {detail[:3]}")

print("\n[Setup] Creating faculty account for grader test...")
r = requests.post(f"{BASE}/auth/register", json={
    "email": "test_faculty_grader@test.com",
    "password": "test123",
    "display_name": "Grader Test Faculty",
    "role": "faculty"
})
if r.status_code != 200 and "already" not in r.text:
    r = requests.post(f"{BASE}/auth/login", json={
        "email": "test_faculty_grader@test.com",
        "password": "test123"
    })
if r.status_code != 200:
    print(f"FATAL: {r.text[:200]}")
    sys.exit(1)

faculty_token = r.json()["access_token"]
faculty_headers = {"Authorization": f"Bearer {faculty_token}"}

# Also create a student
r = requests.post(f"{BASE}/auth/register", json={
    "email": "test_student_grader@test.com",
    "password": "test123",
    "display_name": "Grader Test Student",
    "role": "student"
})
if r.status_code != 200 and "already" not in r.text:
    r = requests.post(f"{BASE}/auth/login", json={
        "email": "test_student_grader@test.com",
        "password": "test123"
    })
student_token = r.json()["access_token"]
student_headers = {"Authorization": f"Bearer {student_token}"}
student_id = r.json()["user_id"]

# Create catalog + semester + course offering
r = requests.post(f"{BASE}/academic/catalog", headers=faculty_headers, json={
    "code": "CS401", "title": "Multi-Lang Programming", "credits": 3
})
catalog_id = r.json()["id"]

r = requests.post(f"{BASE}/academic/semesters", headers=faculty_headers, json={
    "name": "Grader Test Sem",
    "start_date": "2026-01-01",
    "end_date": "2026-12-31"
})
sem_id = r.json()["id"]

r = requests.post(f"{BASE}/academic/teacher/courses", headers=faculty_headers, json={
    "course_catalog_id": catalog_id,
    "semester_id": sem_id,
    "section_number": "CS401-A",
    "max_capacity": 30
})
offering_id = r.json()["id"]

# Enroll student
r = requests.post(f"{BASE}/enrollments/", json={
    "student_id": student_id,
    "course_offering_id": offering_id
})
print(f"  Enrollment: {r.status_code}")

# Test cases shared across languages
test_cases = json.dumps([
    {"stdin": "2 3", "expected_stdout": "5"},
    {"stdin": "10 20", "expected_stdout": "30"},
])

import json

# ─── JAVA ───
print("\n[Java] Creating assignment + submitting...")
r = requests.post(f"{BASE}/academic/teacher/assignments", headers=faculty_headers, json={
    "course_offering_id": offering_id,
    "title": "Java Sum",
    "description": "Read two ints, print sum",
    "max_marks": 100,
    "hidden_test_cases": test_cases,
})
java_assign_id = r.json()["id"]

java_code = '''
import java.util.Scanner;
public class Solution {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int a = sc.nextInt(), b = sc.nextInt();
        System.out.println(a + b);
    }
}
'''
r = requests.post(f"{BASE}/academic/student/assignments/{java_assign_id}/submit",
    headers=student_headers, json={"source_code": java_code, "language": "java"})
lang_check("Java sum submission", r.json())

# ─── GO ───
print("\n[Go] Creating assignment + submitting...")
r = requests.post(f"{BASE}/academic/teacher/assignments", headers=faculty_headers, json={
    "course_offering_id": offering_id,
    "title": "Go Sum",
    "description": "Read two ints, print sum",
    "max_marks": 100,
    "hidden_test_cases": test_cases,
})
go_assign_id = r.json()["id"]

go_code = '''
package main
import "fmt"
func main() {
    var a, b int
    fmt.Scan(&a, &b)
    fmt.Println(a + b)
}
'''
r = requests.post(f"{BASE}/academic/student/assignments/{go_assign_id}/submit",
    headers=student_headers, json={"source_code": go_code, "language": "go"})
lang_check("Go sum submission", r.json())

# ─── RUST ───
print("\n[Rust] Creating assignment + submitting...")
r = requests.post(f"{BASE}/academic/teacher/assignments", headers=faculty_headers, json={
    "course_offering_id": offering_id,
    "title": "Rust Sum",
    "description": "Read two ints, print sum",
    "max_marks": 100,
    "hidden_test_cases": test_cases,
})
rust_assign_id = r.json()["id"]

rust_code = '''
use std::io;
fn main() {
    let mut input = String::new();
    io::stdin().read_line(&mut input).unwrap();
    let nums: Vec<i32> = input.trim().split_whitespace().map(|x| x.parse().unwrap()).collect();
    println!("{}", nums[0] + nums[1]);
}
'''
r = requests.post(f"{BASE}/academic/student/assignments/{rust_assign_id}/submit",
    headers=student_headers, json={"source_code": rust_code, "language": "rust"})
lang_check("Rust sum submission", r.json())

# ─── NODE.JS ───
print("\n[Node.js] Creating assignment + submitting...")
r = requests.post(f"{BASE}/academic/teacher/assignments", headers=faculty_headers, json={
    "course_offering_id": offering_id,
    "title": "Node Sum",
    "description": "Read two ints, print sum",
    "max_marks": 100,
    "hidden_test_cases": test_cases,
})
node_assign_id = r.json()["id"]

node_code = '''
const readline = require('readline');
const rl = readline.createInterface({ input: process.stdin });
rl.on('line', (line) => {
    const [a, b] = line.trim().split(' ').map(Number);
    console.log(a + b);
    rl.close();
});
'''
r = requests.post(f"{BASE}/academic/student/assignments/{node_assign_id}/submit",
    headers=student_headers, json={"source_code": node_code, "language": "node-js"})
lang_check("Node.js sum submission", r.json())

# ─── C# ───
print("\n[C#] Creating assignment + submitting...")
r = requests.post(f"{BASE}/academic/teacher/assignments", headers=faculty_headers, json={
    "course_offering_id": offering_id,
    "title": "C# Sum",
    "description": "Read two ints, print sum",
    "max_marks": 100,
    "hidden_test_cases": test_cases,
})
cs_assign_id = r.json()["id"]

cs_code = '''
using System;
class Solution {
    static void Main() {
        string[] parts = Console.ReadLine().Split(' ');
        int a = int.Parse(parts[0]), b = int.Parse(parts[1]);
        Console.WriteLine(a + b);
    }
}
'''
r = requests.post(f"{BASE}/academic/student/assignments/{cs_assign_id}/submit",
    headers=student_headers, json={"source_code": cs_code, "language": "csharp"})
lang_check("C# sum submission", r.json())

# Summary
total = OK + FAIL + SKIP
print(f"\n{'='*40}")
print(f"Results: {OK} passed, {FAIL} failed, {SKIP} skipped (runtime not available)")
print(f"{'='*40}")
if FAIL > 0:
    sys.exit(1)
