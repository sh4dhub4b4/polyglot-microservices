import enum


class UserRole(enum.Enum):
    ADMIN = "admin"
    FACULTY = "faculty"
    STUDENT = "student"


class TenantType(enum.Enum):
    UNIVERSITY = "university"
    DEPARTMENT = "department"
    COURSE = "course"


class AssignmentStatus(enum.Enum):
    DRAFT = "draft"
    PUBLISHED = "published"
    CLOSED = "closed"


class SubmissionStatus(enum.Enum):
    SUBMITTED = "submitted"
    GRADED = "graded"
    LATE = "late"
    RESUBMITTED = "resubmitted"


class ExamStatus(enum.Enum):
    DRAFT = "draft"
    PUBLISHED = "published"
    SCHEDULED = "scheduled"
    ACTIVE = "active"
    COMPLETED = "completed"


class ExamSessionStatus(enum.Enum):
    IN_PROGRESS = "in_progress"
    PAUSED = "paused"
    DISCONNECTED = "disconnected"
    SUBMITTED = "submitted"
    TERMINATED = "terminated"


class AuditAction(enum.Enum):
    GRADE_OVERRIDE = "grade_override"
    EXAM_BLUR_STRIKE = "exam_blur_strike"
    EXAM_FULLSCREEN_EXIT = "exam_fullscreen_exit"
    CREDIT_ALLOCATION = "credit_allocation"
    FORCE_WASM_TOGGLE = "force_wasm_toggle"
    MODULE_REORDER = "module_reorder"
    FLAG_SUBMISSION = "flag_submission"

