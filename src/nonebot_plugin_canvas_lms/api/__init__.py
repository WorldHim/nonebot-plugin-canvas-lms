from enum import StrEnum

from nonebot_plugin_canvas_lms.api.announcement import (
    get_announcement,
    list_announcements,
)
from nonebot_plugin_canvas_lms.api.assignment import (
    AssignmentBucket,
    get_assignment,
    list_assignments,
)
from nonebot_plugin_canvas_lms.api.course import (
    list_courses,
)
from nonebot_plugin_canvas_lms.api.file import (
    download_file_bytes,
    extract_announcement_files,
    extract_assignment_files,
    get_announcement_files,
    get_assignment_files,
    get_course_files,
)
from nonebot_plugin_canvas_lms.api.todo import (
    list_todo,
)
from nonebot_plugin_canvas_lms.api.user import (
    get_current_user,
)


class ObjectType(StrEnum):
    COURSE = "course"
    ASSIGNMENT = "assignment"
    ANNOUNCEMENT = "announcement"

__all__ = [
    "AssignmentBucket",
    "download_file_bytes",
    "extract_announcement_files",
    "extract_assignment_files",
    "get_announcement",
    "get_announcement_files",
    "get_assignment",
    "get_assignment_files",
    "get_course_files",
    "get_current_user",
    "list_announcements",
    "list_assignments",
    "list_courses",
    "list_todo"
]
