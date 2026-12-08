from collections.abc import Callable
from datetime import tzinfo

from nonebot_plugin_canvas_lms.core.store import CourseRecord
from nonebot_plugin_canvas_lms.poll.diff import ChangeType, Event
from nonebot_plugin_canvas_lms.renderer import *

EventRenderer = Callable[[dict[str, CourseRecord], Event, tzinfo], str]


def _render_course(_courses: dict[str, CourseRecord], event: Event, _tz: tzinfo) -> str:
    old, new = event.diff
    if event.is_created:
        return render_courses([new])[0]
    if event.is_removed:
        return f"~~{render_courses([old])[0]}~~"
    return f"{render_courses([new])[0]} ← ~~{render_courses([old])[0]}~~"


def _render_assignment(courses: dict[str, CourseRecord], event: Event, tz: tzinfo) -> str:
    course_name = (courses.get(event.course_id, {})).get("name")
    course_code = (courses.get(event.course_id, {})).get("course_code")
    old, new = event.diff
    if event.is_created:
        return f"**{course_code}** **{course_name}**: {render_assignments([new], tz)[0]}"
    if event.is_removed:
        return f"**{course_code}** **{course_name}**: ~~{render_assignments([old], tz)[0]}~~"
    return f"**{course_code}** **{course_name}**: {render_assignments([new], tz)[0]} ← ~~{render_assignments([old], tz)[0]}~~"


def _render_announcement(courses: dict[str, CourseRecord], event: Event, _tz: tzinfo) -> str:
    course_name = (courses.get(event.course_id, {})).get("name")
    course_code = (courses.get(event.course_id, {})).get("course_code")
    old, new = event.diff
    if event.is_created:
        return f"**{course_code}** **{course_name}**: {render_announcements([new])[0]}"
    if event.is_removed:
        return f"**{course_code}** **{course_name}**: ~~{render_announcements([old])[0]}~~"
    return f"**{course_code}** **{course_name}**: {render_announcements([new])[0]} ← ~~{render_announcements([old])[0]}~~"


RENDERERS: dict[ChangeType, EventRenderer] = {
    ChangeType.COURSE: _render_course,
    ChangeType.ASSIGNMENT: _render_assignment,
    ChangeType.ANNOUNCEMENT: _render_announcement,
}


def render_event(courses: dict[str, CourseRecord], event: Event, tz: tzinfo) -> str:
    renderer = RENDERERS.get(event.type)
    return renderer(courses, event, tz) if renderer else ""
