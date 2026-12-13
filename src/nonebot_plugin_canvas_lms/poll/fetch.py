from collections import defaultdict

from nonebot_plugin_canvas_lms.api import *
from nonebot_plugin_canvas_lms.core.config import Config
from nonebot_plugin_canvas_lms.core.store import (
    AnnouncementRecord,
    AssignmentRecord,
    CourseRecord,
    FullRecord,
)
from nonebot_plugin_canvas_lms.poll.reminder import REMIND_HOURS


async def fetch(config: Config) -> FullRecord:
    courses_list = list(await list_courses(config))

    courses = {
        str(c.id): CourseRecord(
            name=c.name,
            course_code=c.course_code,
            html_url=c.html_url,
            id=c.id,
        )
        for c in courses_list
    }
    assignments = defaultdict(dict)
    announcements = defaultdict(dict)

    for course in courses_list:
        for assignment in await list_assignments(config, course.id):
            submission = getattr(assignment, "submission", {})
            assignments[str(course.id)][str(assignment.id)] = AssignmentRecord(
                name=assignment.name,
                due_at=assignment.due_at,
                html_url=assignment.html_url,
                submission={
                    "workflow_state": submission.get("workflow_state"),
                    "submitted_at": submission.get("submitted_at"),
                    "grade": submission.get("grade"),
                },
                points_possible=assignment.points_possible,
                grading_type=assignment.grading_type,
                has_file=bool(extract_assignment_files(assignment)),
                if_reminded=[assignment.due_at is None] * len(REMIND_HOURS),
            )
        for announcement in await list_announcements(config, course.id):
            announcements[str(course.id)][str(announcement.id)] = AnnouncementRecord(
                title=announcement.title,
                read_state=announcement.read_state,
                html_url=announcement.html_url,
                has_file=bool(extract_announcement_files(announcement)),
            )

    return FullRecord(
        courses=courses,
        assignments=assignments,
        announcements=announcements,
    )
