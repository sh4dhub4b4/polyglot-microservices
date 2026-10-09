from typing import Optional
from uuid import UUID
from domain.entities import CourseOffering, Enrollment, EnrollmentStatus
from use_cases.ports import CourseOfferingRepository, EnrollmentRepository
from infrastructure.supabase_client import get_client


class SupabaseCourseOfferingRepository(CourseOfferingRepository):
    def get_by_id(self, offering_id: UUID) -> Optional[CourseOffering]:
        result = get_client().table("course_offerings").select("*").eq("id", str(offering_id)).limit(1).execute()  # type: ignore
        if not result.data:
            return None
        r = result.data[0]
        return CourseOffering(
            id=r["id"],
            course_catalog_id=r["course_catalog_id"],
            semester_id=r["semester_id"],
            faculty_id=r["faculty_id"],
            section_number=r["section_number"],
            max_capacity=r["max_capacity"],
        )

    def get_active_enrollment_count(self, offering_id: UUID) -> int:
        result = get_client().table("enrollments").select("*", count="exact").eq("course_offering_id", str(offering_id)).eq("status", EnrollmentStatus.ACTIVE.value).execute()  # type: ignore
        return result.count if result.count is not None else len(result.data)


class SupabaseEnrollmentRepository(EnrollmentRepository):
    def get_by_student_and_offering(self, student_id: UUID, offering_id: UUID) -> Optional[Enrollment]:
        result = get_client().table("enrollments").select("*").eq("student_id", str(student_id)).eq("course_offering_id", str(offering_id)).limit(1).execute()  # type: ignore
        if not result.data:
            return None
        r = result.data[0]
        return Enrollment(
            id=r["id"],
            student_id=r["student_id"],
            course_offering_id=r["course_offering_id"],
            status=EnrollmentStatus(r["status"].upper()) if r.get("status") else EnrollmentStatus.ACTIVE,
            enrollment_date=r.get("enrollment_date"),
            dropped_date=r.get("dropped_date"),
        )

    def save(self, enrollment: Enrollment) -> None:
        get_client().table("enrollments").insert({
            "id": str(enrollment.id),
            "student_id": str(enrollment.student_id),
            "course_offering_id": str(enrollment.course_offering_id),
            "status": enrollment.status.value.lower(),
            "enrollment_date": enrollment.enrollment_date.isoformat(),
            "dropped_date": enrollment.dropped_date.isoformat() if enrollment.dropped_date else None,
        }).execute()  # type: ignore
