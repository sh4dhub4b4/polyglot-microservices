from fastapi import APIRouter, Depends, HTTPException, status, Header
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Optional
from datetime import datetime
from uuid6 import uuid7
import json

from infrastructure.supabase_client import get_client
from infrastructure.orm_models import ExamStatus, ExamSessionStatus
from use_cases.grader_service import run_grader
from use_cases.auth_service import decode_access_token

security = HTTPBearer(auto_error=False)
router = APIRouter(prefix="/api/v1/academic", tags=["Exams"])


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
    if user["role"] != "faculty":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Faculty only action.")
    return user


def require_student(user: dict = Depends(get_current_user)) -> dict:
    if user["role"] != "student":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Student only action.")
    return user


def _serialize_question(q: dict, hide_hidden: bool = True) -> dict:
    result = {
        "id": str(q["id"]),
        "exam_id": str(q["exam_id"]),
        "title": q["title"],
        "description": q.get("description"),
        "language": q.get("language"),
        "max_marks": q.get("max_marks"),
        "starter_code": q.get("starter_code"),
        "sort_order": q.get("sort_order"),
    }
    if not hide_hidden:
        result["hidden_test_cases"] = json.loads(q["hidden_test_cases"]) if q.get("hidden_test_cases") else []
    return result


# ─── Teacher: Exam CRUD ───

@router.post("/teacher/exams", summary="[Faculty] Create exam", status_code=201)
def teacher_create_exam(body: dict, faculty: dict = Depends(require_faculty)):
    offering = get_client().table("course_offerings").select("*").eq("id", body["course_offering_id"]).eq("faculty_id", faculty["id"]).limit(1).execute()
    if not offering.data:
        raise HTTPException(status_code=404, detail="Course offering not found or not yours.")
    exam = {
        "id": str(uuid7()),
        "course_offering_id": body["course_offering_id"],
        "faculty_id": faculty["id"],
        "tenant_id": faculty["tenant_id"],
        "title": body["title"],
        "description": body.get("description", ""),
        "start_time": body.get("start_time"),
        "end_time": body.get("end_time"),
        "max_attempts": body.get("max_attempts", 1),
        "configuration": json.dumps(body.get("configuration", {})),
        "status": ExamStatus.DRAFT.value,
    }
    result = get_client().table("exams").insert(exam).execute()
    r = result.data[0]
    return {"id": str(r["id"]), "title": r["title"], "status": r["status"]}


@router.get("/teacher/exams", summary="[Faculty] List my exams")
def teacher_list_exams(faculty: dict = Depends(require_faculty)):
    courses = get_client().table("course_offerings").select("id").eq("faculty_id", faculty["id"]).execute()
    course_ids = [c["id"] for c in courses.data]
    if not course_ids:
        return []
    all_exams = []
    for cid in course_ids:
        exams = get_client().table("exams").select("*").eq("course_offering_id", cid).execute()
        for e in exams.data:
            all_exams.append({
                "id": str(e["id"]),
                "course_offering_id": str(e["course_offering_id"]),
                "title": e["title"],
                "description": e.get("description"),
                "start_time": e.get("start_time"),
                "end_time": e.get("end_time"),
                "max_attempts": e.get("max_attempts"),
                "status": e.get("status"),
                "created_at": e.get("created_at"),
            })
    return all_exams


@router.get("/teacher/exams/{exam_id}", summary="[Faculty] Get exam details with questions")
def teacher_get_exam(exam_id: str, faculty: dict = Depends(require_faculty)):
    exam = get_client().table("exams").select("*").eq("id", exam_id).eq("faculty_id", faculty["id"]).limit(1).execute()
    if not exam.data:
        raise HTTPException(status_code=404, detail="Exam not found or not yours.")
    e = exam.data[0]
    questions = get_client().table("exam_questions").select("*").eq("exam_id", exam_id).order("sort_order").execute()
    return {
        "id": str(e["id"]),
        "course_offering_id": str(e["course_offering_id"]),
        "title": e["title"],
        "description": e.get("description"),
        "start_time": e.get("start_time"),
        "end_time": e.get("end_time"),
        "max_attempts": e.get("max_attempts"),
        "configuration": json.loads(e["configuration"]) if e.get("configuration") else {},
        "status": e.get("status"),
        "created_at": e.get("created_at"),
        "questions": [_serialize_question(q, hide_hidden=False) for q in questions.data],
    }


@router.patch("/teacher/exams/{exam_id}", summary="[Faculty] Update exam")
def teacher_update_exam(exam_id: str, body: dict, faculty: dict = Depends(require_faculty)):
    exam = get_client().table("exams").select("*").eq("id", exam_id).eq("faculty_id", faculty["id"]).limit(1).execute()
    if not exam.data:
        raise HTTPException(status_code=404, detail="Exam not found or not yours.")
    updates = {}
    for k in ("title", "description", "start_time", "end_time", "max_attempts", "status"):
        if k in body:
            updates[k] = body[k]
    if "configuration" in body:
        updates["configuration"] = json.dumps(body["configuration"])
    updates["updated_at"] = datetime.utcnow().isoformat()
    get_client().table("exams").update(updates).eq("id", exam_id).execute()
    return {"status": "updated", "id": exam_id}


@router.delete("/teacher/exams/{exam_id}", summary="[Faculty] Delete exam")
def teacher_delete_exam(exam_id: str, faculty: dict = Depends(require_faculty)):
    exam = get_client().table("exams").select("*").eq("id", exam_id).eq("faculty_id", faculty["id"]).limit(1).execute()
    if not exam.data:
        raise HTTPException(status_code=404, detail="Exam not found or not yours.")
    get_client().table("exam_questions").delete().eq("exam_id", exam_id).execute()
    get_client().table("exam_sessions").delete().eq("exam_id", exam_id).execute()
    get_client().table("exams").delete().eq("id", exam_id).execute()
    return {"status": "deleted"}


# ─── Teacher: Question Management ───

@router.post("/teacher/exams/{exam_id}/questions", summary="[Faculty] Add question to exam", status_code=201)
def teacher_add_question(exam_id: str, body: dict, faculty: dict = Depends(require_faculty)):
    exam = get_client().table("exams").select("*").eq("id", exam_id).eq("faculty_id", faculty["id"]).limit(1).execute()
    if not exam.data:
        raise HTTPException(status_code=404, detail="Exam not found or not yours.")
    existing = get_client().table("exam_questions").select("*").eq("exam_id", exam_id).execute()
    sort_order = body.get("sort_order", len(existing.data))
    question = {
        "id": str(uuid7()),
        "exam_id": exam_id,
        "title": body["title"],
        "description": body.get("description", ""),
        "language": body.get("language", "python"),
        "max_marks": body.get("max_marks", 100.0),
        "hidden_test_cases": json.dumps(body.get("hidden_test_cases", [])),
        "starter_code": body.get("starter_code", ""),
        "sort_order": sort_order,
    }
    result = get_client().table("exam_questions").insert(question).execute()
    r = result.data[0]
    return {"id": str(r["id"]), "title": r["title"], "status": "created"}


@router.get("/teacher/exams/{exam_id}/questions", summary="[Faculty] List exam questions")
def teacher_list_questions(exam_id: str, faculty: dict = Depends(require_faculty)):
    exam = get_client().table("exams").select("*").eq("id", exam_id).eq("faculty_id", faculty["id"]).limit(1).execute()
    if not exam.data:
        raise HTTPException(status_code=404, detail="Exam not found or not yours.")
    questions = get_client().table("exam_questions").select("*").eq("exam_id", exam_id).order("sort_order").execute()
    return [_serialize_question(q, hide_hidden=False) for q in questions.data]


@router.patch("/teacher/exams/{exam_id}/questions/{question_id}", summary="[Faculty] Update question")
def teacher_update_question(exam_id: str, question_id: str, body: dict, faculty: dict = Depends(require_faculty)):
    exam = get_client().table("exams").select("*").eq("id", exam_id).eq("faculty_id", faculty["id"]).limit(1).execute()
    if not exam.data:
        raise HTTPException(status_code=404, detail="Exam not found or not yours.")
    question = get_client().table("exam_questions").select("*").eq("id", question_id).eq("exam_id", exam_id).limit(1).execute()
    if not question.data:
        raise HTTPException(status_code=404, detail="Question not found.")
    updates = {}
    for k in ("title", "description", "language", "max_marks", "starter_code", "sort_order"):
        if k in body:
            updates[k] = body[k]
    if "hidden_test_cases" in body:
        updates["hidden_test_cases"] = json.dumps(body["hidden_test_cases"])
    get_client().table("exam_questions").update(updates).eq("id", question_id).execute()
    return {"status": "updated", "id": question_id}


@router.delete("/teacher/exams/{exam_id}/questions/{question_id}", summary="[Faculty] Delete question")
def teacher_delete_question(exam_id: str, question_id: str, faculty: dict = Depends(require_faculty)):
    exam = get_client().table("exams").select("*").eq("id", exam_id).eq("faculty_id", faculty["id"]).limit(1).execute()
    if not exam.data:
        raise HTTPException(status_code=404, detail="Exam not found or not yours.")
    question = get_client().table("exam_questions").select("*").eq("id", question_id).eq("exam_id", exam_id).limit(1).execute()
    if not question.data:
        raise HTTPException(status_code=404, detail="Question not found.")
    get_client().table("exam_questions").delete().eq("id", question_id).execute()
    return {"status": "deleted"}


# ─── Teacher: Session Viewing ───

@router.get("/teacher/exams/{exam_id}/sessions", summary="[Faculty] View all sessions for exam")
def teacher_view_sessions(exam_id: str, faculty: dict = Depends(require_faculty)):
    exam = get_client().table("exams").select("*").eq("id", exam_id).eq("faculty_id", faculty["id"]).limit(1).execute()
    if not exam.data:
        raise HTTPException(status_code=404, detail="Exam not found or not yours.")
    sessions = get_client().table("exam_sessions").select("*").eq("exam_id", exam_id).execute()
    result = []
    for s in sessions.data:
        user = get_client().table("users").select("*").eq("id", s["student_id"]).limit(1).execute()
        student_name = user.data[0].get("display_name") or user.data[0]["email"] if user.data else s["student_id"]
        submissions = get_client().table("exam_submissions").select("*").eq("session_id", s["id"]).execute()
        total_marks = sum(sub.get("marks_awarded") or 0 for sub in submissions.data)
        result.append({
            "id": str(s["id"]),
            "student_id": str(s["student_id"]),
            "student_name": student_name,
            "status": s.get("status"),
            "started_at": s.get("started_at"),
            "submitted_at": s.get("submitted_at"),
            "total_marks": total_marks,
            "submissions_count": len(submissions.data),
        })
    return result


@router.get("/teacher/exams/{exam_id}/sessions/{session_id}", summary="[Faculty] View specific session with submissions")
def teacher_view_session_detail(exam_id: str, session_id: str, faculty: dict = Depends(require_faculty)):
    exam = get_client().table("exams").select("*").eq("id", exam_id).eq("faculty_id", faculty["id"]).limit(1).execute()
    if not exam.data:
        raise HTTPException(status_code=404, detail="Exam not found or not yours.")
    session = get_client().table("exam_sessions").select("*").eq("id", session_id).eq("exam_id", exam_id).limit(1).execute()
    if not session.data:
        raise HTTPException(status_code=404, detail="Session not found.")
    s = session.data[0]
    user = get_client().table("users").select("*").eq("id", s["student_id"]).limit(1).execute()
    student_name = user.data[0].get("display_name") or user.data[0]["email"] if user.data else s["student_id"]
    submissions = get_client().table("exam_submissions").select("*").eq("session_id", session_id).execute()
    return {
        "id": str(s["id"]),
        "student_id": str(s["student_id"]),
        "student_name": student_name,
        "status": s.get("status"),
        "started_at": s.get("started_at"),
        "submitted_at": s.get("submitted_at"),
        "submissions": [{
            "id": str(sub["id"]),
            "question_id": str(sub["question_id"]),
            "source_code": sub.get("source_code"),
            "language": sub.get("language"),
            "tests_passed": sub.get("tests_passed"),
            "tests_total": sub.get("tests_total"),
            "marks_awarded": sub.get("marks_awarded"),
            "grader_feedback": sub.get("grader_feedback"),
            "submitted_at": sub.get("submitted_at"),
        } for sub in submissions.data],
    }


# ─── Student: Exam Access ───

@router.get("/student/exams", summary="[Student] List available exams")
def student_list_exams(student: dict = Depends(require_student)):
    enrollments = get_client().table("enrollments").select("*").eq("student_id", student["id"]).eq("status", "active").execute()
    course_ids = [e["course_offering_id"] for e in enrollments.data]
    if not course_ids:
        return []
    all_exams = []
    for cid in course_ids:
        exams = get_client().table("exams").select("*").eq("course_offering_id", cid).in_("status", ["published", "scheduled", "active"]).execute()
        for e in exams.data:
            all_exams.append({
                "id": str(e["id"]),
                "course_offering_id": str(e["course_offering_id"]),
                "title": e["title"],
                "description": e.get("description"),
                "start_time": e.get("start_time"),
                "end_time": e.get("end_time"),
                "status": e.get("status"),
            })
    return all_exams


@router.post("/student/exams/{exam_id}/start", summary="[Student] Start exam session")
def student_start_exam(exam_id: str, student: dict = Depends(require_student)):
    exam = get_client().table("exams").select("*").eq("id", exam_id).in_("status", ["published", "scheduled", "active"]).limit(1).execute()
    if not exam.data:
        raise HTTPException(status_code=404, detail="Exam not found or not available.")
    e = exam.data[0]
    enrollment = get_client().table("enrollments").select("*").eq("student_id", student["id"]).eq("course_offering_id", e["course_offering_id"]).eq("status", "active").limit(1).execute()
    if not enrollment.data:
        raise HTTPException(status_code=403, detail="Not enrolled in this course.")
    existing = get_client().table("exam_sessions").select("*").eq("exam_id", exam_id).eq("student_id", student["id"]).in_("status", ["in_progress", "paused"]).limit(1).execute()
    if existing.data:
        return {"session_id": str(existing.data[0]["id"]), "status": existing.data[0]["status"]}
    attempts = get_client().table("exam_sessions").select("*").eq("exam_id", exam_id).eq("student_id", student["id"]).execute()
    if len(attempts.data) >= (e.get("max_attempts") or 1):
        raise HTTPException(status_code=400, detail="Maximum attempts reached.")
    session = {
        "id": str(uuid7()),
        "exam_id": exam_id,
        "student_id": student["id"],
        "status": ExamSessionStatus.IN_PROGRESS.value,
        "started_at": datetime.utcnow().isoformat(),
    }
    result = get_client().table("exam_sessions").insert(session).execute()
    return {"session_id": str(result.data[0]["id"]), "status": "in_progress"}


@router.get("/student/exams/{exam_id}/session", summary="[Student] Get my session and questions")
def student_get_session(exam_id: str, student: dict = Depends(require_student)):
    session = get_client().table("exam_sessions").select("*").eq("exam_id", exam_id).eq("student_id", student["id"]).in_("status", ["in_progress", "paused"]).limit(1).execute()
    if not session.data:
        raise HTTPException(status_code=404, detail="No active session. Start the exam first.")
    s = session.data[0]
    questions = get_client().table("exam_questions").select("*").eq("exam_id", exam_id).order("sort_order").execute()
    submissions = get_client().table("exam_submissions").select("*").eq("session_id", s["id"]).execute()
    sub_map = {sub["question_id"]: sub for sub in submissions.data}
    exam = get_client().table("exams").select("*").eq("id", exam_id).limit(1).execute()
    exam_data = exam.data[0] if exam.data else {}
    return {
        "session_id": str(s["id"]),
        "status": s.get("status"),
        "started_at": s.get("started_at"),
        "end_time": exam_data.get("end_time"),
        "questions": [{
            "id": str(q["id"]),
            "title": q["title"],
            "description": q.get("description"),
            "language": q.get("language"),
            "max_marks": q.get("max_marks"),
            "starter_code": q.get("starter_code"),
            "sort_order": q.get("sort_order"),
            "submission": {
                "id": str(sub_map[q["id"]]["id"]),
                "tests_passed": sub_map[q["id"]].get("tests_passed"),
                "tests_total": sub_map[q["id"]].get("tests_total"),
                "marks_awarded": sub_map[q["id"]].get("marks_awarded"),
                "submitted_at": sub_map[q["id"]].get("submitted_at"),
            } if q["id"] in sub_map else None,
        } for q in questions.data],
    }


@router.post("/student/exams/{exam_id}/submit", summary="[Student] Submit answer for a question")
def student_submit_answer(exam_id: str, body: dict, student: dict = Depends(require_student)):
    session = get_client().table("exam_sessions").select("*").eq("exam_id", exam_id).eq("student_id", student["id"]).in_("status", ["in_progress", "paused"]).limit(1).execute()
    if not session.data:
        raise HTTPException(status_code=404, detail="No active session.")
    s = session.data[0]
    question = get_client().table("exam_questions").select("*").eq("id", body["question_id"]).eq("exam_id", exam_id).limit(1).execute()
    if not question.data:
        raise HTTPException(status_code=404, detail="Question not found.")
    q = question.data[0]
    result = run_grader(
        source_code=body.get("source_code", ""),
        language=body.get("language", q.get("language", "python")),
        hidden_test_cases=q.get("hidden_test_cases") or "[]",
        max_marks=q.get("max_marks", 100.0),
    )
    existing = get_client().table("exam_submissions").select("*").eq("session_id", s["id"]).eq("question_id", body["question_id"]).limit(1).execute()
    sub_data = {
        "source_code": body.get("source_code", ""),
        "language": body.get("language", q.get("language", "python")),
        "tests_passed": result.tests_passed,
        "tests_total": result.tests_total,
        "marks_awarded": result.marks_awarded,
        "stdout": result.stdout,
        "stderr": result.stderr,
        "grader_feedback": "; ".join(result.grader_feedback),
        "submitted_at": datetime.utcnow().isoformat(),
    }
    if existing.data:
        get_client().table("exam_submissions").update(sub_data).eq("id", existing.data[0]["id"]).execute()
        submission_id = existing.data[0]["id"]
    else:
        sub = {
            "id": str(uuid7()),
            "session_id": s["id"],
            "exam_id": exam_id,
            "question_id": body["question_id"],
            "student_id": student["id"],
            **sub_data,
        }
        r = get_client().table("exam_submissions").insert(sub).execute()
        submission_id = r.data[0]["id"]
    return {
        "submission_id": str(submission_id),
        "tests_passed": result.tests_passed,
        "tests_total": result.tests_total,
        "marks_awarded": result.marks_awarded,
        "feedback": result.grader_feedback,
    }


@router.post("/student/exams/{exam_id}/finish", summary="[Student] Finish exam")
def student_finish_exam(exam_id: str, student: dict = Depends(require_student)):
    session = get_client().table("exam_sessions").select("*").eq("exam_id", exam_id).eq("student_id", student["id"]).in_("status", ["in_progress", "paused"]).limit(1).execute()
    if not session.data:
        raise HTTPException(status_code=404, detail="No active session.")
    get_client().table("exam_sessions").update({
        "status": ExamSessionStatus.SUBMITTED.value,
        "submitted_at": datetime.utcnow().isoformat(),
    }).eq("id", session.data[0]["id"]).execute()
    return {"status": "submitted"}


@router.get("/student/exams/{exam_id}/results", summary="[Student] View my exam results")
def student_view_results(exam_id: str, student: dict = Depends(require_student)):
    sessions = get_client().table("exam_sessions").select("*").eq("exam_id", exam_id).eq("student_id", student["id"]).eq("status", ExamSessionStatus.SUBMITTED.value).order("submitted_at", desc=True).limit(1).execute()
    if not sessions.data:
        raise HTTPException(status_code=404, detail="No completed session found.")
    s = sessions.data[0]
    submissions = get_client().table("exam_submissions").select("*").eq("session_id", s["id"]).execute()
    questions = get_client().table("exam_questions").select("*").eq("exam_id", exam_id).order("sort_order").execute()
    q_map = {q["id"]: q for q in questions.data}
    total_marks = 0
    max_marks = 0
    results = []
    for sub in submissions.data:
        q = q_map.get(sub["question_id"], {})
        marks = sub.get("marks_awarded") or 0
        total_marks += marks
        max_marks += q.get("max_marks") or 0
        results.append({
            "question_id": str(sub["question_id"]),
            "question_title": q.get("title", ""),
            "tests_passed": sub.get("tests_passed"),
            "tests_total": sub.get("tests_total"),
            "marks_awarded": marks,
            "max_marks": q.get("max_marks"),
            "feedback": sub.get("grader_feedback"),
            "submitted_at": sub.get("submitted_at"),
        })
    return {
        "session_id": str(s["id"]),
        "submitted_at": s.get("submitted_at"),
        "total_marks": total_marks,
        "max_marks": max_marks,
        "percentage": round(total_marks / max_marks * 100, 1) if max_marks > 0 else 0,
        "results": results,
    }
