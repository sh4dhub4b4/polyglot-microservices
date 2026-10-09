from fastapi import APIRouter, Depends, HTTPException, status

from presentation.schemas import EnrollStudentRequest, EnrollmentResponse
from infrastructure.repositories import SupabaseCourseOfferingRepository, SupabaseEnrollmentRepository
from use_cases.enroll_student import EnrollStudentUseCase, EnrollmentError

router = APIRouter(prefix="/api/v1/enrollments", tags=["Enrollments"])


def get_enrollment_use_case():
    course_repo = SupabaseCourseOfferingRepository()
    enrollment_repo = SupabaseEnrollmentRepository()
    return EnrollStudentUseCase(course_repo, enrollment_repo)


@router.post("/",
    response_model=EnrollmentResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Enroll a student in a course offering")
def enroll_student(
    request: EnrollStudentRequest,
    use_case: EnrollStudentUseCase = Depends(get_enrollment_use_case)
):
    try:
        enrollment = use_case.execute(
            student_id=request.student_id,
            offering_id=request.course_offering_id
        )
        return enrollment
    except EnrollmentError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Internal server error")
