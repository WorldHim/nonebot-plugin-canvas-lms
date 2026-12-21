from collections.abc import Callable
from datetime import tzinfo

from nonebot_plugin_canvas_lms.core.store import CourseRecord, FullRecord
from nonebot_plugin_canvas_lms.core.time import format_remaining_time, parse_datetime
from nonebot_plugin_canvas_lms.poll.diff import Event, ObjectType
from nonebot_plugin_canvas_lms.renderer.announcement import render_announcement
from nonebot_plugin_canvas_lms.renderer.assignment import render_assignment
from nonebot_plugin_canvas_lms.renderer.course import render_course

EventRenderer = Callable[[dict[str, CourseRecord], Event, tzinfo], str]


def _render_course(_courses: dict[str, CourseRecord], event: Event, _tz: tzinfo) -> str:
    old, new = event.diff
    rendered_old = render_course(old)
    rendered_new = render_course(new)
    if rendered_old == rendered_new:
        return ""
    if event.is_created:
        return rendered_new
    if event.is_removed:
        return f"~~{rendered_old}~~"
    return f"{rendered_new} ← ~~{rendered_old}~~"


def _course_label(courses: dict[str, CourseRecord], course_id: str):
    course = courses.get(course_id, {})
    name = course.get("name")
    code = course.get("course_code")
    if name is None or code is None:
        return ""
    return f"**{code}** **{name}**: "


def _render_assignment(
    courses: dict[str, CourseRecord], event: Event, tz: tzinfo
) -> str:
    course_label = _course_label(courses, event.course_id)
    old, new = event.diff
    rendered_old = render_assignment(old, tz)
    rendered_new = render_assignment(new, tz)
    if rendered_old == rendered_new:
        return ""
    if event.is_created:
        return f"{course_label}{rendered_new}"
    if event.is_removed:
        return f"{course_label}~~{rendered_old}~~"
    return f"{course_label}{rendered_new} ← ~~{rendered_old}~~"


def _render_announcement(
    courses: dict[str, CourseRecord], event: Event, _tz: tzinfo
) -> str:
    course_label = _course_label(courses, event.course_id)
    old, new = event.diff
    rendered_old = render_announcement(old)
    rendered_new = render_announcement(new)
    if rendered_old == rendered_new:
        return ""
    if event.is_created:
        return f"{course_label}{rendered_new}"
    if event.is_removed:
        return f"{course_label}~~{rendered_old}~~"
    return f"{course_label}{rendered_new} ← ~~{rendered_old}~~"


def render_time_reminder(
    current: FullRecord,
    reminder: tuple[str, str, int],
    tz: tzinfo,
) -> str:
    """渲染单份作业的截止提醒。"""
    course_id, assignment_id, _stage = reminder
    assignment = current.assignments[course_id][assignment_id]
    due = parse_datetime(assignment["due_at"])
    remaining = format_remaining_time(due)
    return f"{render_assignment(assignment, tz)} — {remaining}"


RENDERERS: dict[ObjectType, EventRenderer] = {
    ObjectType.COURSE: _render_course,
    ObjectType.ASSIGNMENT: _render_assignment,
    ObjectType.ANNOUNCEMENT: _render_announcement,
}

assert set(RENDERERS) == set(ObjectType), "RENDERERS must cover every ObjectType"


def render_event(courses: dict[str, CourseRecord], event: Event, tz: tzinfo) -> str:
    renderer = RENDERERS.get(event.type)
    return renderer(courses, event, tz) if renderer else ""
