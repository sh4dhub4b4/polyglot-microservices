from fastapi import APIRouter, Depends, HTTPException, status
from uuid import UUID

from presentation.schemas import CustomPodRequest, CustomPodResponse
from infrastructure.supabase_client import get_client

router = APIRouter(prefix="/api/v1/teacher", tags=["Teacher Dashboard"])


@router.get("/courses/{faculty_id}",
    summary="List courses for a faculty member",
    description="Returns all course offerings taught by the specified faculty member.")
def get_faculty_courses(faculty_id: UUID):
    result = get_client().table("course_offerings").select("*").eq("faculty_id", str(faculty_id)).execute()
    return [{"id": str(c["id"]), "section_number": c["section_number"], "max_capacity": c["max_capacity"]} for c in result.data]


@router.post("/env/customize",
    response_model=CustomPodResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a custom sandbox environment")
def customize_environment(request: CustomPodRequest):
    base = get_client().table("pod_catalog").select("*").eq("id", request.base_image).limit(1).execute()
    if not base.data:
        raise HTTPException(status_code=404, detail="Base image not found")
    base_pod = base.data[0]
    custom = {
        "id": request.custom_env_id,
        "name": f"{base_pod['name']} (Customized)",
        "docker_image": base_pod["docker_image"],
        "language": base_pod["language"],
        "is_gui": base_pod.get("is_gui", False),
        "base_cost": request.base_cost,
        "custom_env_id": request.custom_env_id,
        "owner_faculty_id": str(request.faculty_id) if request.faculty_id else None,
        "custom_init_script": request.custom_init_script,
    }
    try:
        result = get_client().table("pod_catalog").insert(custom).execute()
        return result.data[0]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
