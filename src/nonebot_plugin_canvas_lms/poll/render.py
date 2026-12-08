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


def _course_label(courses: dict[str, CourseRecord], course_id: str):
    course = courses.get(course_id, {})
    name = course.get("name")
    code = course.get("course_code")
    if name is None or code is None:
        return ""
    return f"**{code}** **{name}**: "


def _render_assignment(courses: dict[str, CourseRecord], event: Event, tz: tzinfo) -> str:
    old, new = event.diff
    if event.is_created:
        return f"{_course_label(courses, event.course_id)}{render_assignments([new], tz)[0]}"
    if event.is_removed:
        return f"{_course_label(courses, event.course_id)}~~{render_assignments([old], tz)[0]}~~"
    return f"{_course_label(courses, event.course_id)}{render_assignments([new], tz)[0]} ← ~~{render_assignments([old], tz)[0]}~~"


def _render_announcement(courses: dict[str, CourseRecord], event: Event, _tz: tzinfo) -> str:
    old, new = event.diff
    if event.is_created:
        return f"{_course_label(courses, event.course_id)}{render_announcements([new])[0]}"
    if event.is_removed:
        return f"{_course_label(courses, event.course_id)}~~{render_announcements([old])[0]}~~"
    return f"{_course_label(courses, event.course_id)}{render_announcements([new])[0]} ← ~~{render_announcements([old])[0]}~~"


RENDERERS: dict[ChangeType, EventRenderer] = {
    ChangeType.COURSE: _render_course,
    ChangeType.ASSIGNMENT: _render_assignment,
    ChangeType.ANNOUNCEMENT: _render_announcement,
}


def render_event(courses: dict[str, CourseRecord], event: Event, tz: tzinfo) -> str:
    renderer = RENDERERS.get(event.type)
    return renderer(courses, event, tz) if renderer else ""
