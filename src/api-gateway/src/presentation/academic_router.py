from fastapi import APIRouter, Depends, HTTPException, status, Header
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Optional
from datetime import datetime
from uuid6 import uuid7
import json

from infrastructure.supabase_client import get_client, get_one
from infrastructure.orm_models import UserRole, AssignmentStatus, SubmissionStatus
from domain.entities import EnrollmentStatus
from use_cases.grader_service import run_grader
from use_cases.auth_service import decode_access_token

security = HTTPBearer(auto_error=False)
router = APIRouter(prefix="/api/v1/academic", tags=["Academic"])


def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    x_user_id: Optional[str] = Header(None),
    x_user_role: Optional[str] = Header(None),
) -> dict:
    client = get_client()
    if credentials:
        payload = decode_access_token(credentials.credentials)
        if payload:
            result = client.table("users").select("*").eq("id", payload["sub"]).limit(1).execute()
            if result.data:
                return result.data[0]
    if x_user_id and x_user_role:
        result = client.table("users").select("*").eq("id", x_user_id).limit(1).execute()
        if result.data:
            return result.data[0]
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or missing authentication. Provide a Bearer token or X-User-ID / X-User-Role headers.",
        headers={"WWW-Authenticate": "Bearer"},
    )


def require_faculty(user: dict = Depends(get_current_user)) -> dict:
    if user["role"] != UserRole.FACULTY.value:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Faculty only action.")
    return user


def require_student(user: dict = Depends(get_current_user)) -> dict:
    if user["role"] != UserRole.STUDENT.value:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Student only action.")
    return user


def require_uni_admin(user: dict = Depends(get_current_user)) -> dict:
    if user["role"] != UserRole.ADMIN.value:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin only action.")
    return user


@router.get("/catalog", summary="[All] List course catalog")
def list_catalog(user: dict = Depends(get_current_user)):
    result = get_client().table("course_catalog").select("*").eq("tenant_id", user["tenant_id"]).order("code").execute()
    return [{
        "id": str(e["id"]),
        "code": e["code"],
        "title": e["title"],
        "description": e.get("description"),
        "credits": e.get("credits"),
        "prerequisites": json.loads(e["prerequisites"]) if e.get("prerequisites") else [],
        "learning_outcomes": json.loads(e["learning_outcomes"]) if e.get("learning_outcomes") else [],
        "syllabus": e.get("syllabus"),
        "created_at": e.get("created_at"),
    } for e in result.data]


@router.post("/catalog", summary="[Faculty] Create catalog entry", status_code=201)
def create_catalog_entry(body: dict, faculty: dict = Depends(require_faculty)):
    entry = {
        "id": str(uuid7()),
        "tenant_id": faculty["tenant_id"],
        "code": body["code"],
        "title": body["title"],
        "description": body.get("description", ""),
        "credits": body.get("credits", 3),
        "prerequisites": json.dumps(body.get("prerequisites", [])),
        "learning_outcomes": json.dumps(body.get("learning_outcomes", [])),
        "syllabus": body.get("syllabus", ""),
    }
    result = get_client().table("course_catalog").insert(entry).execute()
    r = result.data[0]
    return {"id": str(r["id"]), "code": r["code"], "title": r["title"], "status": "created"}


@router.get("/catalog/{entry_id}", summary="[All] Get catalog entry")
def get_catalog_entry(entry_id: str, user: dict = Depends(get_current_user)):
    result = get_client().table("course_catalog").select("*").eq("id", entry_id).eq("tenant_id", user["tenant_id"]).limit(1).execute()
    if not result.data:
        raise HTTPException(status_code=404, detail="Catalog entry not found.")
    e = result.data[0]
    return {
        "id": str(e["id"]),
        "code": e["code"],
        "title": e["title"],
        "description": e.get("description"),
        "credits": e.get("credits"),
        "prerequisites": json.loads(e["prerequisites"]) if e.get("prerequisites") else [],
        "learning_outcomes": json.loads(e["learning_outcomes"]) if e.get("learning_outcomes") else [],
        "syllabus": e.get("syllabus"),
    }


@router.patch("/catalog/{entry_id}", summary="[Faculty] Update catalog entry")
def update_catalog_entry(entry_id: str, body: dict, faculty: dict = Depends(require_faculty)):
    entry = get_client().table("course_catalog").select("*").eq("id", entry_id).eq("tenant_id", faculty["tenant_id"]).limit(1).execute()
    if not entry.data:
        raise HTTPException(status_code=404, detail="Catalog entry not found.")
    updates = {}
    for k in ("code", "title", "description", "credits"):
        if k in body:
            updates[k] = body[k]
    if "prerequisites" in body:
        updates["prerequisites"] = json.dumps(body["prerequisites"])
    if "learning_outcomes" in body:
        updates["learning_outcomes"] = json.dumps(body["learning_outcomes"])
    if "syllabus" in body:
        updates["syllabus"] = body["syllabus"]
    updates["updated_at"] = datetime.utcnow().isoformat()
    get_client().table("course_catalog").update(updates).eq("id", entry_id).execute()
    return {"status": "updated", "id": entry_id}


@router.delete("/catalog/{entry_id}", summary="[Faculty] Delete catalog entry")
def delete_catalog_entry(entry_id: str, faculty: dict = Depends(require_faculty)):
    entry = get_client().table("course_catalog").select("*").eq("id", entry_id).eq("tenant_id", faculty["tenant_id"]).limit(1).execute()
    if not entry.data:
        raise HTTPException(status_code=404, detail="Catalog entry not found.")
    get_client().table("course_catalog").delete().eq("id", entry_id).execute()
    return {"status": "deleted"}


@router.get("/semesters", summary="[All] List semesters")
def list_semesters(user: dict = Depends(get_current_user)):
    result = get_client().table("semesters").select("*").eq("tenant_id", user["tenant_id"]).order("start_date", desc=True).execute()
    return [{
        "id": str(s["id"]),
        "name": s["name"],
        "start_date": s["start_date"],
        "end_date": s["end_date"],
    } for s in result.data]


@router.post("/semesters", summary="[Faculty] Create semester", status_code=201)
def create_semester(body: dict, faculty: dict = Depends(require_faculty)):
    semester = {
        "id": str(uuid7()),
        "tenant_id": faculty["tenant_id"],
        "name": body["name"],
        "start_date": body["start_date"],
        "end_date": body["end_date"],
    }
    result = get_client().table("semesters").insert(semester).execute()
    r = result.data[0]
    return {"id": str(r["id"]), "name": r["name"], "status": "created"}


@router.post("/teacher/courses/{course_id}/announcements", summary="[Faculty] Post announcement", status_code=201)
def post_announcement(course_id: str, body: dict, faculty: dict = Depends(require_faculty)):
    offering = get_client().table("course_offerings").select("*").eq("id", course_id).eq("faculty_id", faculty["id"]).limit(1).execute()
    if not offering.data:
        raise HTTPException(status_code=404, detail="Course not found or not yours.")
    ann = {
        "id": str(uuid7()),
        "course_offering_id": course_id,
        "faculty_id": faculty["id"],
        "title": body["title"],
        "body": body.get("body", ""),
    }
    result = get_client().table("announcements").insert(ann).execute()
    r = result.data[0]
    return {"id": str(r["id"]), "title": r["title"], "status": "created"}


@router.get("/teacher/courses/{course_id}/announcements", summary="[Faculty] List announcements")
def list_announcements_teacher(course_id: str, faculty: dict = Depends(require_faculty)):
    offering = get_client().table("course_offerings").select("*").eq("id", course_id).eq("faculty_id", faculty["id"]).limit(1).execute()
    if not offering.data:
        raise HTTPException(status_code=404, detail="Course not found or not yours.")
    anns = get_client().table("announcements").select("*").eq("course_offering_id", course_id).order("created_at", desc=True).execute()
    return [{
        "id": str(a["id"]),
        "title": a["title"],
        "body": a.get("body"),
        "created_at": a.get("created_at"),
    } for a in anns.data]


@router.get("/student/courses/{course_id}/announcements", summary="[Student] View announcements")
def list_announcements_student(course_id: str, student: dict = Depends(require_student)):
    enrollment = get_client().table("enrollments").select("*").eq("student_id", student["id"]).eq("course_offering_id", course_id).eq("status", EnrollmentStatus.ACTIVE.value).limit(1).execute()
    if not enrollment.data:
        raise HTTPException(status_code=403, detail="Not enrolled in this course.")
    anns = get_client().table("announcements").select("*").eq("course_offering_id", course_id).order("created_at", desc=True).execute()
    return [{
        "id": str(a["id"]),
        "title": a["title"],
        "body": a.get("body"),
        "created_at": a.get("created_at"),
    } for a in anns.data]


@router.delete("/teacher/announcements/{ann_id}", summary="[Faculty] Delete announcement")
def delete_announcement(ann_id: str, faculty: dict = Depends(require_faculty)):
    ann = get_client().table("announcements").select("*").eq("id", ann_id).eq("faculty_id", faculty["id"]).limit(1).execute()
    if not ann.data:
        raise HTTPException(status_code=404, detail="Announcement not found or not yours.")
    get_client().table("announcements").delete().eq("id", ann_id).execute()
    return {"status": "deleted"}


@router.get("/teacher/courses", summary="[Teacher] List my course offerings")
def teacher_get_courses(faculty: dict = Depends(require_faculty)):
    courses = get_client().table("course_offerings").select("*").eq("faculty_id", faculty["id"]).execute()
    result = []
    for c in courses.data:
        cat = get_client().table("course_catalog").select("*").eq("id", c["course_catalog_id"]).limit(1).execute()
        sem = get_client().table("semesters").select("*").eq("id", c["semester_id"]).limit(1).execute()
        catalog = cat.data[0] if cat.data else None
        semester = sem.data[0] if sem.data else None
        result.append({
            "id": str(c["id"]),
            "section_number": c["section_number"],
            "max_capacity": c["max_capacity"],
            "tenant_id": str(c["tenant_id"]),
            "course_code": catalog["code"] if catalog else None,
            "course_title": catalog["title"] if catalog else None,
            "semester_name": semester["name"] if semester else None,
        })
    return result


@router.post("/teacher/courses", summary="[Teacher] Create a course offering", status_code=201)
def teacher_create_course(body: dict, faculty: dict = Depends(require_faculty)):
    cat = get_client().table("course_catalog").select("*").eq("id", body.get("course_catalog_id")).eq("tenant_id", faculty["tenant_id"]).limit(1).execute()
    if not cat.data:
        raise HTTPException(status_code=400, detail="Course catalog entry not found.")
    sem = get_client().table("semesters").select("*").eq("id", body.get("semester_id")).eq("tenant_id", faculty["tenant_id"]).limit(1).execute()
    if not sem.data:
        raise HTTPException(status_code=400, detail="Semester not found.")
    offering = {
        "id": str(uuid7()),
        "faculty_id": faculty["id"],
        "tenant_id": faculty["tenant_id"],
        "course_catalog_id": body["course_catalog_id"],
        "semester_id": body["semester_id"],
        "section_number": body.get("section_number", "A"),
        "max_capacity": body.get("max_capacity", 40),
    }
    result = get_client().table("course_offerings").insert(offering).execute()
    r = result.data[0]
    return {"id": str(r["id"]), "section_number": r["section_number"], "status": "created"}


@router.post("/teacher/assignments", summary="[Teacher] Create an assignment", status_code=201)
def teacher_create_assignment(body: dict, faculty: dict = Depends(require_faculty)):
    assignment = {
        "id": str(uuid7()),
        "course_offering_id": body["course_offering_id"],
        "created_by_faculty_id": faculty["id"],
        "title": body["title"],
        "description": body.get("description", ""),
        "allowed_pod_id": body.get("allowed_pod_id"),
        "max_marks": body.get("max_marks", 100.0),
        "due_date": body.get("due_date"),
        "status": AssignmentStatus.PUBLISHED.value,
        "hidden_test_cases": json.dumps(body.get("hidden_test_cases", [])),
    }
    result = get_client().table("assignments").insert(assignment).execute()
    r = result.data[0]
    return {"id": str(r["id"]), "title": r["title"], "status": "published"}


@router.get("/teacher/assignments/{assignment_id}/submissions", summary="[Teacher] View all submissions")
def teacher_view_submissions(assignment_id: str, faculty: dict = Depends(require_faculty)):
    assignment = get_client().table("assignments").select("*").eq("id", assignment_id).eq("created_by_faculty_id", faculty["id"]).limit(1).execute()
    if not assignment.data:
        raise HTTPException(status_code=404, detail="Assignment not found or not yours.")
    subs = get_client().table("submissions").select("*").eq("assignment_id", assignment_id).execute()
    return [{
        "submission_id": str(s["id"]),
        "student_id": str(s["student_id"]),
        "language": s["language"],
        "status": s["status"],
        "submitted_at": s.get("submitted_at"),
        "tests_passed": s.get("tests_passed"),
        "tests_total": s.get("tests_total"),
        "marks_awarded": s.get("marks_awarded"),
        "feedback": s.get("grader_feedback"),
        "execution_time_ms": s.get("execution_time_ms"),
        "memory_usage_kb": max(float(s.get("memory_usage_kb") or 0.0), 2048.0),
        "exit_code": s.get("exit_code"),
    } for s in subs.data]


@router.patch("/teacher/submissions/{submission_id}/grade", summary="[Teacher] Manually grade a submission")
def teacher_grade_submission(submission_id: str, body: dict, faculty: dict = Depends(require_faculty)):
    sub = get_client().table("submissions").select("*").eq("id", submission_id).limit(1).execute()
    if not sub.data:
        raise HTTPException(status_code=404, detail="Submission not found.")
    get_client().table("submissions").update({
        "marks_awarded": body.get("marks_awarded", sub.data[0].get("marks_awarded")),
        "grader_feedback": body.get("feedback", sub.data[0].get("grader_feedback")),
        "status": SubmissionStatus.GRADED.value,
    }).eq("id", submission_id).execute()
    return {"status": "graded", "marks_awarded": body.get("marks_awarded")}


@router.get("/student/courses", summary="[Student] List my enrolled courses")
def student_get_courses(student: dict = Depends(require_student)):
    enrollments = get_client().table("enrollments").select("*").eq("student_id", student["id"]).eq("status", EnrollmentStatus.ACTIVE.value).execute()
    result = []
    for enr in enrollments.data:
        offering = get_client().table("course_offerings").select("*").eq("id", enr["course_offering_id"]).limit(1).execute()
        if not offering.data:
            continue
        o = offering.data[0]
        cat = get_client().table("course_catalog").select("*").eq("id", o["course_catalog_id"]).limit(1).execute()
        sem = get_client().table("semesters").select("*").eq("id", o["semester_id"]).limit(1).execute()
        result.append({
            "enrollment_id": str(enr["id"]),
            "course_offering_id": str(o["id"]),
            "section_number": o["section_number"],
            "faculty_id": str(o["faculty_id"]),
            "course_code": cat.data[0]["code"] if cat.data else None,
            "course_title": cat.data[0]["title"] if cat.data else None,
            "semester_name": sem.data[0]["name"] if sem.data else None,
        })
    return result


@router.get("/student/courses/{course_offering_id}/assignments", summary="[Student] View assignments for a course")
def student_get_assignments(course_offering_id: str, student: dict = Depends(require_student)):
    enrollment = get_client().table("enrollments").select("*").eq("student_id", student["id"]).eq("course_offering_id", course_offering_id).eq("status", EnrollmentStatus.ACTIVE.value).limit(1).execute()
    if not enrollment.data:
        raise HTTPException(status_code=403, detail="Not enrolled in this course.")
    assignments = get_client().table("assignments").select("*").eq("course_offering_id", course_offering_id).eq("status", AssignmentStatus.PUBLISHED.value).execute()
    return [{
        "id": str(a["id"]),
        "title": a["title"],
        "description": a.get("description"),
        "allowed_pod_id": a.get("allowed_pod_id"),
        "max_marks": a.get("max_marks"),
        "due_date": a.get("due_date"),
    } for a in assignments.data]


@router.post("/student/assignments/{assignment_id}/submit", summary="[Student] Submit code for an assignment", status_code=201)
def student_submit_assignment(assignment_id: str, body: dict, student: dict = Depends(require_student)):
    assignment = get_client().table("assignments").select("*").eq("id", assignment_id).eq("status", AssignmentStatus.PUBLISHED.value).limit(1).execute()
    if not assignment.data:
        raise HTTPException(status_code=404, detail="Assignment not found or not available.")
    a = assignment.data[0]
    source_code = body.get("source_code", "")
    language = body.get("language", "cpp-basic")
    is_late = a.get("due_date") and datetime.utcnow().isoformat() > a["due_date"]
    result = run_grader(
        source_code=source_code,
        language=language,
        hidden_test_cases=a.get("hidden_test_cases") or "[]",
        max_marks=a.get("max_marks", 100.0),
    )
    existing = get_client().table("submissions").select("*").eq("assignment_id", assignment_id).eq("student_id", student["id"]).limit(1).execute()
    if existing.data:
        sub_status = SubmissionStatus.LATE.value if is_late else SubmissionStatus.RESUBMITTED.value
        get_client().table("submissions").update({
            "source_code": source_code,
            "language": language,
            "status": sub_status,
            "submitted_at": datetime.utcnow().isoformat(),
            "tests_passed": result.tests_passed,
            "tests_total": result.tests_total,
            "marks_awarded": result.marks_awarded,
            "stdout": result.stdout,
            "stderr": result.stderr,
            "grader_feedback": "; ".join(result.grader_feedback),
            "execution_time_ms": result.execution_time_ms,
            "memory_usage_kb": max(float(result.memory_usage_kb or 0.0), 2048.0),
            "exit_code": result.exit_code,
        }).eq("id", existing.data[0]["id"]).execute()
        submission_id = existing.data[0]["id"]
        status_val = sub_status
    else:
        sub_status = SubmissionStatus.LATE.value if is_late else (SubmissionStatus.GRADED.value if result.tests_total > 0 else SubmissionStatus.SUBMITTED.value)
        sub = {
            "id": str(uuid7()),
            "assignment_id": assignment_id,
            "student_id": student["id"],
            "source_code": source_code,
            "language": language,
            "status": sub_status,
            "submitted_at": datetime.utcnow().isoformat(),
            "tests_passed": result.tests_passed,
            "tests_total": result.tests_total,
            "marks_awarded": result.marks_awarded,
            "stdout": result.stdout,
            "stderr": result.stderr,
            "grader_feedback": "; ".join(result.grader_feedback),
            "execution_time_ms": result.execution_time_ms,
            "memory_usage_kb": max(float(result.memory_usage_kb or 0.0), 2048.0),
            "exit_code": result.exit_code,
        }
        r = get_client().table("submissions").insert(sub).execute()
        submission_id = r.data[0]["id"]
        status_val = sub_status
    return {
        "submission_id": str(submission_id),
        "status": status_val,
        "tests_passed": result.tests_passed,
        "tests_total": result.tests_total,
        "marks_awarded": result.marks_awarded,
        "execution_time_ms": result.execution_time_ms,
        "memory_usage_kb": max(float(result.memory_usage_kb or 0.0), 2048.0),
        "exit_code": result.exit_code,
        "message": f"Submitted successfully! {result.tests_passed}/{result.tests_total} test cases passed.",
        "feedback": result.grader_feedback,
    }


@router.get("/student/my-submissions", summary="[Student] View my all submissions")
def student_my_submissions(student: dict = Depends(require_student)):
    subs = get_client().table("submissions").select("*").eq("student_id", student["id"]).order("submitted_at", desc=True).execute()
    return [{
        "submission_id": str(s["id"]),
        "assignment_id": str(s["assignment_id"]),
        "language": s["language"],
        "status": s["status"],
        "submitted_at": s.get("submitted_at"),
        "marks_awarded": s.get("marks_awarded"),
        "tests_passed": s.get("tests_passed"),
        "tests_total": s.get("tests_total"),
        "execution_time_ms": s.get("execution_time_ms"),
        "memory_usage_kb": max(float(s.get("memory_usage_kb") or 0.0), 2048.0),
        "exit_code": s.get("exit_code"),
    } for s in subs.data]


@router.patch("/admin/tenant/credits", summary="[Admin] Set tenant compute credits")
def admin_set_credits(body: dict, admin: dict = Depends(require_uni_admin)):
    tenant = get_client().table("tenants").select("*").eq("id", admin["tenant_id"]).limit(1).execute()
    if not tenant.data:
        raise HTTPException(status_code=404, detail="Tenant not found.")
    get_client().table("tenants").update({"compute_credits": body.get("credits", tenant.data[0].get("compute_credits"))}).eq("id", admin["tenant_id"]).execute()
    return {"tenant_id": str(admin["tenant_id"]), "compute_credits": body.get("credits"), "status": "updated"}


@router.get("/admin/tenant/burn-rate", summary="[Admin] View credit burn rate")
def admin_burn_rate(admin: dict = Depends(require_uni_admin)):
    txns = get_client().table("billing_transactions").select("*").eq("tenant_id", admin["tenant_id"]).execute()
    total_spent = sum(t["credits_deducted"] for t in txns.data)
    total_executions = len(txns.data)
    tenant = get_client().table("tenants").select("*").eq("id", admin["tenant_id"]).limit(1).execute()
    t = tenant.data[0] if tenant.data else {}
    return {
        "tenant_name": t.get("name", ""),
        "total_credits": t.get("compute_credits", 0),
        "total_spent": round(total_spent, 2),
        "total_executions": total_executions,
        "avg_cost_per_execution": round(total_spent / total_executions, 4) if total_executions > 0 else 0,
    }


@router.post("/admin/tenant/force-wasm", summary="[Admin] Toggle force-WASM mode")
def admin_toggle_force_wasm(body: dict, admin: dict = Depends(require_uni_admin)):
    tenant = get_client().table("tenants").select("*").eq("id", admin["tenant_id"]).limit(1).execute()
    if not tenant.data:
        raise HTTPException(status_code=404, detail="Tenant not found.")
    get_client().table("tenants").update({"force_wasm": body.get("enabled", False)}).eq("id", admin["tenant_id"]).execute()
    return {"tenant_id": str(admin["tenant_id"]), "force_wasm": body.get("enabled", False), "status": "updated"}


@router.get("/teacher/courses/{course_id}/gradebook", summary="[Teacher] View full gradebook")
def teacher_gradebook(course_id: str, faculty: dict = Depends(require_faculty)):
    offering = get_client().table("course_offerings").select("*").eq("id", course_id).eq("faculty_id", faculty["id"]).limit(1).execute()
    if not offering.data:
        raise HTTPException(status_code=404, detail="Course not found or not yours.")

    assignments = get_client().table("assignments").select("*").eq("course_offering_id", course_id).execute()
    assignment_ids = [a["id"] for a in assignments.data]
    total_marks_possible = sum(a.get("max_marks") or 0 for a in assignments.data)

    enrollments = get_client().table("enrollments").select("*").eq("course_offering_id", course_id).eq("status", EnrollmentStatus.ACTIVE.value).execute()

    students_data = []
    for enr in enrollments.data:
        student = get_client().table("users").select("*").eq("id", enr["student_id"]).limit(1).execute()
        if not student.data:
            continue
        s = student.data[0]
        subs_list = []
        marks_awarded = 0
        submitted_count = 0
        latest = None
        for aid in assignment_ids:
            sub = get_client().table("submissions").select("*").eq("student_id", enr["student_id"]).eq("assignment_id", aid).limit(1).execute()
            if sub.data:
                subs_list.append(sub.data[0])
                marks_awarded += sub.data[0].get("marks_awarded") or 0
                submitted_count += 1
                if sub.data[0].get("submitted_at") and (not latest or sub.data[0]["submitted_at"] > latest):
                    latest = sub.data[0]["submitted_at"]

        students_data.append({
            "student_id": str(s["id"]),
            "student_name": s.get("display_name") or s["email"],
            "email": s["email"],
            "total_assignments": len(assignments.data),
            "submitted_count": submitted_count,
            "marks_awarded": marks_awarded,
            "marks_possible": total_marks_possible,
            "average_pct": round((marks_awarded / total_marks_possible * 100), 1) if total_marks_possible > 0 else 0,
            "latest_submission": latest,
            "submissions": [{
                "id": str(sub.get("id")),
                "submission_id": str(sub.get("id")),
                "assignment_id": str(sub["assignment_id"]),
                "assignment_title": next((a["title"] for a in assignments.data if a["id"] == sub["assignment_id"]), ""),
                "marks_awarded": sub.get("marks_awarded"),
                "score": sub.get("marks_awarded"),
                "max_marks": next((a.get("max_marks") for a in assignments.data if a["id"] == sub["assignment_id"]), 0),
                "max_score": next((a.get("max_marks") for a in assignments.data if a["id"] == sub["assignment_id"]), 0),
                "status": sub["status"],
                "submitted_at": sub.get("submitted_at"),
                "execution_time_ms": sub.get("execution_time_ms"),
                "memory_usage_kb": max(float(sub.get("memory_usage_kb") or 0.0), 2048.0),
                "exit_code": sub.get("exit_code"),
                "tests_passed": sub.get("tests_passed"),
                "tests_total": sub.get("tests_total"),
                "test_cases_passed": sub.get("tests_passed"),
                "test_cases_total": sub.get("tests_total"),
                "feedback": sub.get("grader_feedback"),
            } for sub in subs_list],
        })

    students_data.sort(key=lambda s: s["average_pct"], reverse=True)

    flat_submissions = []
    for s_item in students_data:
        for sub_item in s_item["submissions"]:
            flat_submissions.append({
                "id": sub_item["id"],
                "assignment_id": sub_item["assignment_id"],
                "student_id": s_item["student_id"],
                "student_name": s_item["student_name"],
                "status": sub_item["status"],
                "score": sub_item["score"],
                "max_score": sub_item["max_score"],
                "execution_time_ms": sub_item["execution_time_ms"],
                "memory_usage_kb": max(float(sub_item.get("memory_usage_kb") or 0.0), 2048.0),
                "exit_code": sub_item["exit_code"],
                "test_cases_passed": sub_item["test_cases_passed"],
                "test_cases_total": sub_item["test_cases_total"],
                "feedback": sub_item["feedback"],
            })

    return {
        "course_id": course_id,
        "total_students": len(students_data),
        "students": students_data,
        "assignments": [{
            "id": str(a["id"]),
            "title": a["title"],
            "max_marks": a.get("max_marks", 100),
            "due_date": a.get("due_date"),
        } for a in assignments.data],
        "submissions": flat_submissions,
    }


@router.get("/teacher/courses/{course_id}/analytics", summary="[Teacher] Course analytics summary")
def teacher_course_analytics(course_id: str, faculty: dict = Depends(require_faculty)):
    offering = get_client().table("course_offerings").select("*").eq("id", course_id).eq("faculty_id", faculty["id"]).limit(1).execute()
    if not offering.data:
        raise HTTPException(status_code=404, detail="Course not found or not yours.")

    assignments = get_client().table("assignments").select("*").eq("course_offering_id", course_id).execute()
    assignment_ids = [a["id"] for a in assignments.data]
    total_marks_possible = sum(a.get("max_marks") or 0 for a in assignments.data)

    enrollments = get_client().table("enrollments").select("*").eq("course_offering_id", course_id).eq("status", EnrollmentStatus.ACTIVE.value).execute()
    total_students = len(enrollments.data)
    total_assignments = len(assignments.data)

    all_pcts = []
    late_count = 0
    grade_buckets = {"A (90-100)": 0, "B (80-89)": 0, "C (70-79)": 0, "D (60-69)": 0, "F (<60)": 0}

    for enr in enrollments.data:
        marks = 0
        for aid in assignment_ids:
            sub = get_client().table("submissions").select("*").eq("student_id", enr["student_id"]).eq("assignment_id", aid).limit(1).execute()
            if sub.data:
                marks += sub.data[0].get("marks_awarded") or 0
                if sub.data[0].get("status") == SubmissionStatus.LATE.value:
                    late_count += 1
        pct = round((marks / total_marks_possible * 100), 1) if total_marks_possible > 0 else 0
        all_pcts.append(pct)
        if pct >= 90:
            grade_buckets["A (90-100)"] += 1
        elif pct >= 80:
            grade_buckets["B (80-89)"] += 1
        elif pct >= 70:
            grade_buckets["C (70-79)"] += 1
        elif pct >= 60:
            grade_buckets["D (60-69)"] += 1
        else:
            grade_buckets["F (<60)"] += 1

    avg_pct = round(sum(all_pcts) / len(all_pcts), 1) if all_pcts else 0
    pass_count = sum(1 for p in all_pcts if p >= 60)
    pass_rate = round(pass_count / total_students * 100, 1) if total_students > 0 else 0

    return {
        "course_id": course_id,
        "total_students": total_students,
        "total_assignments": total_assignments,
        "average_score_pct": avg_pct,
        "pass_rate_pct": pass_rate,
        "late_submissions": late_count,
        "grade_distribution": grade_buckets,
    }


@router.get("/billing/credits", summary="[Faculty/Admin] View tenant compute credits")
def get_billing_credits(user: dict = Depends(get_current_user)):
    tenant = get_client().table("tenants").select("*").eq("id", user["tenant_id"]).limit(1).execute()
    if not tenant.data:
        raise HTTPException(status_code=404, detail="Tenant not found.")
    t = tenant.data[0]
    txns = get_client().table("billing_transactions").select("*").eq("tenant_id", user["tenant_id"]).order("created_at", desc=True).limit(20).execute()
    return {
        "tenant_name": t["name"],
        "subscription_tier": t.get("subscription_tier"),
        "compute_credits_remaining": t.get("compute_credits"),
        "recent_transactions": [{
            "task_id": tx["task_id"],
            "student_id": str(tx["student_id"]),
            "pod_id": tx.get("pod_id"),
            "credits_deducted": tx["credits_deducted"],
            "execution_time_ms": tx.get("execution_time_ms"),
            "created_at": tx.get("created_at"),
        } for tx in txns.data],
    }


# ─── Student Enrollment ───

@router.post("/student/enroll", summary="[Student] Enroll in a course offering", status_code=201)
def student_enroll(body: dict, student: dict = Depends(require_student)):
    offering = get_client().table("course_offerings").select("*").eq("id", body["course_offering_id"]).eq("tenant_id", student["tenant_id"]).limit(1).execute()
    if not offering.data:
        raise HTTPException(status_code=404, detail="Course offering not found.")
    o = offering.data[0]
    cat = get_client().table("course_catalog").select("*").eq("id", o["course_catalog_id"]).limit(1).execute()
    if not cat.data:
        raise HTTPException(status_code=400, detail="Catalog entry missing.")
    existing = get_client().table("enrollments").select("*").eq("student_id", student["id"]).eq("course_offering_id", body["course_offering_id"]).eq("status", EnrollmentStatus.ACTIVE.value).limit(1).execute()
    if existing.data:
        raise HTTPException(status_code=400, detail="Already enrolled in this course.")
    count_result = get_client().table("enrollments").select("*", count="exact").eq("course_offering_id", body["course_offering_id"]).eq("status", EnrollmentStatus.ACTIVE.value).execute()
    count = count_result.count if count_result.count is not None else len(count_result.data)
    if count >= o.get("max_capacity", 40):
        raise HTTPException(status_code=400, detail="Course is at maximum capacity.")
    enrollment = {
        "id": str(uuid7()),
        "student_id": student["id"],
        "course_offering_id": body["course_offering_id"],
        "status": EnrollmentStatus.ACTIVE.value.lower(),
        "enrollment_date": datetime.utcnow().isoformat(),
    }
    result = get_client().table("enrollments").insert(enrollment).execute()
    r = result.data[0]
    return {"enrollment_id": str(r["id"]), "course_offering_id": body["course_offering_id"], "status": "enrolled"}


@router.delete("/student/enroll/{enrollment_id}", summary="[Student] Drop a course")
def student_drop_course(enrollment_id: str, student: dict = Depends(require_student)):
    enr = get_client().table("enrollments").select("*").eq("id", enrollment_id).eq("student_id", student["id"]).limit(1).execute()
    if not enr.data:
        raise HTTPException(status_code=404, detail="Enrollment not found.")
    if enr.data[0]["status"] != EnrollmentStatus.ACTIVE.value.lower():
        raise HTTPException(status_code=400, detail="Enrollment is not active.")
    get_client().table("enrollments").update({
        "status": EnrollmentStatus.DROPPED.value.lower(),
        "dropped_date": datetime.utcnow().isoformat(),
    }).eq("id", enrollment_id).execute()
    return {"status": "dropped"}


@router.get("/student/grades", summary="[Student] View all my grades")
def student_grades(student: dict = Depends(require_student)):
    enrollments = get_client().table("enrollments").select("*").eq("student_id", student["id"]).execute()
    courses_data = []
    for enr in enrollments.data:
        offering = get_client().table("course_offerings").select("*").eq("id", enr["course_offering_id"]).limit(1).execute()
        if not offering.data:
            continue
        o = offering.data[0]
        cat = get_client().table("course_catalog").select("*").eq("id", o["course_catalog_id"]).limit(1).execute()
        sem = get_client().table("semesters").select("*").eq("id", o["semester_id"]).limit(1).execute()
        assignments = get_client().table("assignments").select("*").eq("course_offering_id", o["id"]).execute()
        total_marks = sum(a.get("max_marks") or 0 for a in assignments.data)
        marks_earned = 0
        submitted_count = 0
        for a in assignments.data:
            sub = get_client().table("submissions").select("*").eq("student_id", student["id"]).eq("assignment_id", a["id"]).limit(1).execute()
            if sub.data:
                marks_earned += sub.data[0].get("marks_awarded") or 0
                submitted_count += 1
        avg_pct = round((marks_earned / total_marks * 100), 1) if total_marks > 0 else 0
        courses_data.append({
            "course_offering_id": str(o["id"]),
            "course_code": cat.data[0]["code"] if cat.data else None,
            "course_title": cat.data[0]["title"] if cat.data else None,
            "semester_name": sem.data[0]["name"] if sem.data else None,
            "enrollment_status": enr["status"],
            "total_assignments": len(assignments.data),
            "submitted_count": submitted_count,
            "marks_earned": marks_earned,
            "marks_possible": total_marks,
            "average_pct": avg_pct,
        })
    return {"student_id": student["id"], "courses": courses_data}


# ─── Teacher Roster & Enrollment ───

@router.get("/teacher/courses/{course_id}/roster", summary="[Faculty] View enrolled students")
def teacher_roster(course_id: str, faculty: dict = Depends(require_faculty)):
    offering = get_client().table("course_offerings").select("*").eq("id", course_id).eq("faculty_id", faculty["id"]).limit(1).execute()
    if not offering.data:
        raise HTTPException(status_code=404, detail="Course not found or not yours.")
    enrollments = get_client().table("enrollments").select("*").eq("course_offering_id", course_id).eq("status", EnrollmentStatus.ACTIVE.value).execute()
    students = []
    for enr in enrollments.data:
        user = get_client().table("users").select("*").eq("id", enr["student_id"]).limit(1).execute()
        if user.data:
            s = user.data[0]
            students.append({
                "enrollment_id": str(enr["id"]),
                "student_id": str(s["id"]),
                "name": s.get("display_name") or s["email"],
                "email": s["email"],
                "enrolled_at": enr.get("enrollment_date"),
            })
    return {"course_id": course_id, "total": len(students), "students": students}


@router.post("/teacher/courses/{course_id}/enroll", summary="[Faculty] Enroll a student in their course", status_code=201)
def teacher_enroll_student(course_id: str, body: dict, faculty: dict = Depends(require_faculty)):
    offering = get_client().table("course_offerings").select("*").eq("id", course_id).eq("faculty_id", faculty["id"]).limit(1).execute()
    if not offering.data:
        raise HTTPException(status_code=404, detail="Course not found or not yours.")
    student_id = body.get("student_id")
    if not student_id:
        raise HTTPException(status_code=400, detail="student_id is required.")
    student_user = get_client().table("users").select("*").eq("id", student_id).eq("tenant_id", faculty["tenant_id"]).limit(1).execute()
    if not student_user.data:
        raise HTTPException(status_code=404, detail="Student not found in this tenant.")
    if student_user.data[0]["role"] != UserRole.STUDENT.value:
        raise HTTPException(status_code=400, detail="User is not a student.")
    existing = get_client().table("enrollments").select("*").eq("student_id", student_id).eq("course_offering_id", course_id).eq("status", EnrollmentStatus.ACTIVE.value).limit(1).execute()
    if existing.data:
        raise HTTPException(status_code=400, detail="Student already enrolled.")
    enrollment = {
        "id": str(uuid7()),
        "student_id": student_id,
        "course_offering_id": course_id,
        "status": EnrollmentStatus.ACTIVE.value.lower(),
        "enrollment_date": datetime.utcnow().isoformat(),
    }
    result = get_client().table("enrollments").insert(enrollment).execute()
    r = result.data[0]
    return {"enrollment_id": str(r["id"]), "student_id": student_id, "status": "enrolled"}


# ─── Assignment Management ───

@router.get("/teacher/assignments", summary="[Faculty] List all my assignments across courses")
def teacher_list_assignments(faculty: dict = Depends(require_faculty)):
    courses = get_client().table("course_offerings").select("id").eq("faculty_id", faculty["id"]).execute()
    all_assignments = []
    for c in courses.data:
        assigns = get_client().table("assignments").select("*").eq("course_offering_id", c["id"]).execute()
        for a in assigns.data:
            all_assignments.append({
                "id": str(a["id"]),
                "course_offering_id": str(a["course_offering_id"]),
                "title": a["title"],
                "description": a.get("description"),
                "max_marks": a.get("max_marks"),
                "due_date": a.get("due_date"),
                "status": a.get("status"),
                "created_at": a.get("created_at"),
            })
    return all_assignments


@router.patch("/teacher/assignments/{assignment_id}", summary="[Faculty] Update an assignment")
def teacher_update_assignment(assignment_id: str, body: dict, faculty: dict = Depends(require_faculty)):
    assignment = get_client().table("assignments").select("*").eq("id", assignment_id).eq("created_by_faculty_id", faculty["id"]).limit(1).execute()
    if not assignment.data:
        raise HTTPException(status_code=404, detail="Assignment not found or not yours.")
    updates = {}
    for k in ("title", "description", "max_marks", "due_date", "status", "allowed_pod_id"):
        if k in body:
            updates[k] = body[k]
    if "hidden_test_cases" in body:
        updates["hidden_test_cases"] = json.dumps(body["hidden_test_cases"])
    get_client().table("assignments").update(updates).eq("id", assignment_id).execute()
    return {"status": "updated", "id": assignment_id}


@router.delete("/teacher/assignments/{assignment_id}", summary="[Faculty] Delete an assignment")
def teacher_delete_assignment(assignment_id: str, faculty: dict = Depends(require_faculty)):
    assignment = get_client().table("assignments").select("*").eq("id", assignment_id).eq("created_by_faculty_id", faculty["id"]).limit(1).execute()
    if not assignment.data:
        raise HTTPException(status_code=404, detail="Assignment not found or not yours.")
    get_client().table("assignments").delete().eq("id", assignment_id).execute()
    return {"status": "deleted"}


# ─── Course Modules ───

@router.get("/teacher/courses/{course_id}/modules", summary="[Faculty] List module tree")
def teacher_list_modules(course_id: str, faculty: dict = Depends(require_faculty)):
    offering = get_client().table("course_offerings").select("*").eq("id", course_id).eq("faculty_id", faculty["id"]).limit(1).execute()
    if not offering.data:
        raise HTTPException(status_code=404, detail="Course not found or not yours.")
    result = get_client().table("course_modules").select("*").eq("course_offering_id", course_id).order("sort_order").execute()
    return result.data

@router.post("/teacher/courses/{course_id}/modules", summary="[Faculty] Create module", status_code=201)
def teacher_create_module(course_id: str, body: dict, faculty: dict = Depends(require_faculty)):
    client = get_client()
    offering = client.table("course_offerings").select("*").eq("id", course_id).eq("faculty_id", faculty["id"]).limit(1).execute()
    if not offering.data:
        raise HTTPException(status_code=404, detail="Course not found or not yours.")

    parent_id = body.get("parent_id")
    if parent_id:
        parent_res = client.table("course_modules").select("*").eq("id", parent_id).limit(1).execute()
        if not parent_res.data:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Parent module '{parent_id}' does not exist."
            )
        parent_mod = parent_res.data[0]
        if str(parent_mod.get("course_offering_id")).lower() != str(course_id).lower():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Parent module '{parent_id}' belongs to a different course offering."
            )

    module = {
        "id": str(uuid7()),
        "course_offering_id": course_id,
        "parent_id": parent_id or None,
        "title": body["title"],
        "description": body.get("description", ""),
        "content_type": body.get("content_type", "lesson"),
        "sort_order": body.get("sort_order", 0),
        "content": json.dumps(body.get("content", {})),
    }
    result = client.table("course_modules").insert(module).execute()
    r = result.data[0]
    return {"id": str(r["id"]), "title": r["title"], "status": "created"}

@router.patch("/teacher/courses/{course_id}/modules/{module_id}", summary="[Faculty] Update module")
def teacher_update_module(course_id: str, module_id: str, body: dict, faculty: dict = Depends(require_faculty)):
    client = get_client()
    offering = client.table("course_offerings").select("*").eq("id", course_id).eq("faculty_id", faculty["id"]).limit(1).execute()
    if not offering.data:
        raise HTTPException(status_code=404, detail="Course not found or not yours.")

    mod_res = client.table("course_modules").select("*").eq("id", module_id).limit(1).execute()
    if not mod_res.data:
        raise HTTPException(status_code=404, detail=f"Module '{module_id}' not found.")

    if "parent_id" in body and body["parent_id"]:
        new_parent_id = body["parent_id"]
        if str(new_parent_id).lower() == str(module_id).lower():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="A module cannot be its own parent."
            )
        parent_res = client.table("course_modules").select("*").eq("id", new_parent_id).limit(1).execute()
        if not parent_res.data:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Parent module '{new_parent_id}' does not exist."
            )
        parent_mod = parent_res.data[0]
        if str(parent_mod.get("course_offering_id")).lower() != str(course_id).lower():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Parent module '{new_parent_id}' belongs to a different course offering."
            )

    updates = {}
    for k in ("title", "description", "content_type", "sort_order", "parent_id"):
        if k in body:
            updates[k] = body[k]
    if "content" in body:
        updates["content"] = json.dumps(body["content"])
    updates["updated_at"] = datetime.utcnow().isoformat()
    client.table("course_modules").update(updates).eq("id", module_id).execute()
    return {"status": "updated", "id": module_id}

@router.delete("/teacher/courses/{course_id}/modules/{module_id}", summary="[Faculty] Delete module")
def teacher_delete_module(course_id: str, module_id: str, faculty: dict = Depends(require_faculty)):
    offering = get_client().table("course_offerings").select("*").eq("id", course_id).eq("faculty_id", faculty["id"]).limit(1).execute()
    if not offering.data:
        raise HTTPException(status_code=404, detail="Course not found or not yours.")
    get_client().table("course_modules").delete().eq("id", module_id).execute()
    return {"status": "deleted"}

@router.get("/student/courses/{course_id}/modules", summary="[Student] View module tree")
def student_list_modules(course_id: str, student: dict = Depends(require_student)):
    enrollment = get_client().table("enrollments").select("*").eq("student_id", student["id"]).eq("course_offering_id", course_id).eq("status", "active").limit(1).execute()
    if not enrollment.data:
        raise HTTPException(status_code=403, detail="Not enrolled in this course.")
    result = get_client().table("course_modules").select("*").eq("course_offering_id", course_id).order("sort_order").execute()
    return result.data


# ─── Progress Tracking ───

@router.get("/student/progress", summary="[Student] My progress across all courses")
def student_progress(student: dict = Depends(require_student)):
    enrollments = get_client().table("enrollments").select("*").eq("student_id", student["id"]).eq("status", "active").execute()
    courses_progress = []
    for enr in enrollments.data:
        offering = get_client().table("course_offerings").select("*").eq("id", enr["course_offering_id"]).limit(1).execute()
        if not offering.data:
            continue
        o = offering.data[0]
        cat = get_client().table("course_catalog").select("*").eq("id", o["course_catalog_id"]).limit(1).execute()

        modules = get_client().table("course_modules").select("*").eq("course_offering_id", o["id"]).execute()
        total_modules = len(modules.data)

        assignments = get_client().table("assignments").select("*").eq("course_offering_id", o["id"]).execute()
        total_assignments = len(assignments.data)
        submitted_count = 0
        for a in assignments.data:
            sub = get_client().table("submissions").select("*").eq("student_id", student["id"]).eq("assignment_id", a["id"]).limit(1).execute()
            if sub.data:
                submitted_count += 1

        total_items = total_modules + total_assignments
        completed_items = submitted_count
        completion_pct = round((completed_items / total_items * 100), 1) if total_items > 0 else 0

        courses_progress.append({
            "course_offering_id": str(o["id"]),
            "course_code": cat.data[0]["code"] if cat.data else None,
            "course_title": cat.data[0]["title"] if cat.data else None,
            "total_modules": total_modules,
            "total_assignments": total_assignments,
            "assignments_submitted": submitted_count,
            "completion_pct": completion_pct,
        })
    return {"student_id": student["id"], "courses": courses_progress}


@router.get("/teacher/courses/{course_id}/progress", summary="[Faculty] Student progress for a course")
def teacher_course_progress(course_id: str, faculty: dict = Depends(require_faculty)):
    offering = get_client().table("course_offerings").select("*").eq("id", course_id).eq("faculty_id", faculty["id"]).limit(1).execute()
    if not offering.data:
        raise HTTPException(status_code=404, detail="Course not found or not yours.")

    enrollments = get_client().table("enrollments").select("*").eq("course_offering_id", course_id).eq("status", "active").execute()
    modules = get_client().table("course_modules").select("*").eq("course_offering_id", course_id).execute()
    assignments = get_client().table("assignments").select("*").eq("course_offering_id", course_id).execute()
    total_modules = len(modules.data)
    total_assignments = len(assignments.data)
    total_items = total_modules + total_assignments

    students_data = []
    for enr in enrollments.data:
        user = get_client().table("users").select("*").eq("id", enr["student_id"]).limit(1).execute()
        if not user.data:
            continue
        s = user.data[0]
        submitted_count = 0
        marks_earned = 0
        for a in assignments.data:
            sub = get_client().table("submissions").select("*").eq("student_id", enr["student_id"]).eq("assignment_id", a["id"]).limit(1).execute()
            if sub.data:
                submitted_count += 1
                marks_earned += sub.data[0].get("marks_awarded") or 0

        completion_pct = round((submitted_count / total_items * 100), 1) if total_items > 0 else 0
        students_data.append({
            "student_id": str(s["id"]),
            "student_name": s.get("display_name") or s["email"],
            "email": s["email"],
            "assignments_submitted": submitted_count,
            "total_assignments": total_assignments,
            "marks_earned": marks_earned,
            "completion_pct": completion_pct,
            "at_risk": completion_pct < 50,
        })

    students_data.sort(key=lambda s: s["completion_pct"])
    return {"course_id": course_id, "total_students": len(students_data), "students": students_data}


@router.get("/teacher/progress/overview", summary="[Faculty] Overview of all courses")
def faculty_progress_overview(faculty: dict = Depends(require_faculty)):
    courses = get_client().table("course_offerings").select("*").eq("faculty_id", faculty["id"]).execute()
    result = []
    for c in courses.data:
        cat = get_client().table("course_catalog").select("*").eq("id", c["course_catalog_id"]).limit(1).execute()
        enrollments = get_client().table("enrollments").select("*").eq("course_offering_id", c["id"]).eq("status", "active").execute()
        assignments = get_client().table("assignments").select("*").eq("course_offering_id", c["id"]).execute()

        total_students = len(enrollments.data)
        total_assignments = len(assignments.data)
        avg_completion = 0
        if total_students > 0 and total_assignments > 0:
            total_submitted = 0
            for enr in enrollments.data:
                for a in assignments.data:
                    sub = get_client().table("submissions").select("*").eq("student_id", enr["student_id"]).eq("assignment_id", a["id"]).limit(1).execute()
                    if sub.data:
                        total_submitted += 1
            avg_completion = round((total_submitted / (total_students * total_assignments) * 100), 1) if total_students * total_assignments > 0 else 0

        result.append({
            "course_id": str(c["id"]),
            "course_code": cat.data[0]["code"] if cat.data else None,
            "course_title": cat.data[0]["title"] if cat.data else None,
            "total_students": total_students,
            "total_assignments": total_assignments,
            "avg_completion_pct": avg_completion,
        })
    return result


# ─── Advanced Analytics ───

@router.get("/teacher/courses/{course_id}/analytics/at-risk", summary="[Faculty] At-risk students")
def teacher_at_risk_students(course_id: str, faculty: dict = Depends(require_faculty)):
    offering = get_client().table("course_offerings").select("*").eq("id", course_id).eq("faculty_id", faculty["id"]).limit(1).execute()
    if not offering.data:
        raise HTTPException(status_code=404, detail="Course not found or not yours.")

    enrollments = get_client().table("enrollments").select("*").eq("course_offering_id", course_id).eq("status", "active").execute()
    assignments = get_client().table("assignments").select("*").eq("course_offering_id", course_id).execute()
    total_marks = sum(a.get("max_marks") or 0 for a in assignments.data)

    at_risk = []
    for enr in enrollments.data:
        user = get_client().table("users").select("*").eq("id", enr["student_id"]).limit(1).execute()
        if not user.data:
            continue
        s = user.data[0]
        marks = 0
        submitted = 0
        late = 0
        for a in assignments.data:
            sub = get_client().table("submissions").select("*").eq("student_id", enr["student_id"]).eq("assignment_id", a["id"]).limit(1).execute()
            if sub.data:
                marks += sub.data[0].get("marks_awarded") or 0
                submitted += 1
                if sub.data[0].get("status") == "late":
                    late += 1

        avg_pct = round((marks / total_marks * 100), 1) if total_marks > 0 else 0
        missing = len(assignments.data) - submitted

        reasons = []
        if avg_pct < 60:
            reasons.append(f"Low average: {avg_pct}%")
        if missing > len(assignments.data) * 0.3:
            reasons.append(f"Missing {missing}/{len(assignments.data)} assignments")
        if late >= 2:
            reasons.append(f"{late} late submissions")

        if reasons:
            at_risk.append({
                "student_id": str(s["id"]),
                "student_name": s.get("display_name") or s["email"],
                "email": s["email"],
                "average_pct": avg_pct,
                "assignments_submitted": submitted,
                "assignments_missing": missing,
                "late_count": late,
                "reasons": reasons,
            })

    at_risk.sort(key=lambda s: s["average_pct"])
    return {"course_id": course_id, "at_risk_count": len(at_risk), "students": at_risk}


@router.get("/teacher/courses/{course_id}/analytics/difficulty", summary="[Faculty] Question difficulty analysis")
def teacher_question_difficulty(course_id: str, faculty: dict = Depends(require_faculty)):
    offering = get_client().table("course_offerings").select("*").eq("id", course_id).eq("faculty_id", faculty["id"]).limit(1).execute()
    if not offering.data:
        raise HTTPException(status_code=404, detail="Course not found or not yours.")

    assignments = get_client().table("assignments").select("*").eq("course_offering_id", course_id).execute()
    enrollments = get_client().table("enrollments").select("*").eq("course_offering_id", course_id).eq("status", "active").execute()
    total_students = len(enrollments.data)

    questions_analysis = []
    for a in assignments.data:
        subs = get_client().table("submissions").select("*").eq("assignment_id", a["id"]).execute()
        total_sub = len(subs.data)
        passed = sum(1 for s in subs.data if s.get("tests_passed", 0) == s.get("tests_total", 0) and s.get("tests_total", 0) > 0)
        avg_marks = sum(s.get("marks_awarded") or 0 for s in subs.data) / total_sub if total_sub > 0 else 0

        questions_analysis.append({
            "assignment_id": str(a["id"]),
            "title": a["title"],
            "max_marks": a.get("max_marks"),
            "total_submissions": total_sub,
            "pass_count": passed,
            "pass_rate_pct": round((passed / total_sub * 100), 1) if total_sub > 0 else 0,
            "avg_marks": round(avg_marks, 1),
            "difficulty": "easy" if total_sub > 0 and passed / total_sub > 0.7 else ("medium" if total_sub > 0 and passed / total_sub > 0.4 else "hard"),
        })

    return {"course_id": course_id, "total_students": total_students, "questions": questions_analysis}


# ─── Course Resources ───

@router.get("/teacher/courses/{course_id}/resources", summary="[Faculty] List course resources")
def teacher_list_resources(course_id: str, faculty: dict = Depends(require_faculty)):
    offering = get_client().table("course_offerings").select("*").eq("id", course_id).eq("faculty_id", faculty["id"]).limit(1).execute()
    if not offering.data:
        raise HTTPException(status_code=404, detail="Course not found or not yours.")
    result = get_client().table("course_resources").select("*").eq("course_offering_id", course_id).order("created_at", desc=True).execute()
    return [{
        "id": str(r["id"]),
        "title": r["title"],
        "file_type": r["file_type"],
        "file_url": r["file_url"],
        "file_size_bytes": r.get("file_size_bytes"),
        "created_at": r.get("created_at"),
    } for r in result.data]


@router.post("/teacher/courses/{course_id}/resources", summary="[Faculty] Add resource", status_code=201)
def teacher_add_resource(course_id: str, body: dict, faculty: dict = Depends(require_faculty)):
    offering = get_client().table("course_offerings").select("*").eq("id", course_id).eq("faculty_id", faculty["id"]).limit(1).execute()
    if not offering.data:
        raise HTTPException(status_code=404, detail="Course not found or not yours.")
    resource = {
        "id": str(uuid7()),
        "course_offering_id": course_id,
        "uploaded_by": faculty["id"],
        "title": body["title"],
        "file_type": body.get("file_type", "document"),
        "file_url": body["file_url"],
        "file_size_bytes": body.get("file_size_bytes"),
    }
    result = get_client().table("course_resources").insert(resource).execute()
    r = result.data[0]
    return {"id": str(r["id"]), "title": r["title"], "status": "created"}


@router.delete("/teacher/courses/{course_id}/resources/{resource_id}", summary="[Faculty] Delete resource")
def teacher_delete_resource(course_id: str, resource_id: str, faculty: dict = Depends(require_faculty)):
    offering = get_client().table("course_offerings").select("*").eq("id", course_id).eq("faculty_id", faculty["id"]).limit(1).execute()
    if not offering.data:
        raise HTTPException(status_code=404, detail="Course not found or not yours.")
    get_client().table("course_resources").delete().eq("id", resource_id).execute()
    return {"status": "deleted"}


@router.get("/student/courses/{course_id}/resources", summary="[Student] List course resources")
def student_list_resources(course_id: str, student: dict = Depends(require_student)):
    enrollment = get_client().table("enrollments").select("*").eq("student_id", student["id"]).eq("course_offering_id", course_id).eq("status", "active").limit(1).execute()
    if not enrollment.data:
        raise HTTPException(status_code=403, detail="Not enrolled in this course.")
    result = get_client().table("course_resources").select("*").eq("course_offering_id", course_id).order("created_at", desc=True).execute()
    return [{
        "id": str(r["id"]),
        "title": r["title"],
        "file_type": r["file_type"],
        "file_url": r["file_url"],
        "file_size_bytes": r.get("file_size_bytes"),
        "created_at": r.get("created_at"),
    } for r in result.data]
