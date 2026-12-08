from collections.abc import Callable
from datetime import tzinfo

from typing import Any
from nonebot_plugin_canvas_lms.poll.diff import ChangeType, Event
from nonebot_plugin_canvas_lms.renderer import *

EventRenderer = Callable[[Event, tzinfo, Any], str]


def _render_course(event: Event, _tz: tzinfo,_course) -> str:
    old, new = event.diff
    if event.is_created:
        return render_courses([new])[0]
    if event.is_removed:
        return f"~~{render_courses([old])[0]}~~"
    return f"{render_courses([new])[0]} ← ~~{render_courses([old])[0]}~~"


def _render_assignment(event: Event, tz: tzinfo,course) -> str:
    course_name = (course.get(event.course_id) or {}).get("name") or event.course_id
    course_code = (course.get(event.course_id) or {}).get("course_code") or event.course_id
    old, new = event.diff
    if event.is_created:
        return f"**{course_code}** **{course_name}**:{render_assignments([new], tz)[0]}"
    if event.is_removed:
        return f"**{course_code}** **{course_name}**:~~{render_assignments([old], tz)[0]}~~"
    return f"**{course_code}** **{course_name}**:{render_assignments([new], tz)[0]} ← ~~{render_assignments([old], tz)[0]}~~"


def _render_announcement(event: Event, _tz: tzinfo,course) -> str:
    course_name = (course.get(event.course_id) or {}).get("name") or event.course_id
    course_code = (course.get(event.course_id) or {}).get("course_code") or event.course_id
    old, new = event.diff
    if event.is_created:
        return f"**{course_code}** **{course_name}**:{render_announcements([new])[0]}"
    if event.is_removed:
        return f"**{course_code}** **{course_name}**:~~{render_announcements([old])[0]}~~"
    return f"**{course_code}** **{course_name}**:{render_announcements([new])[0]} ← ~~{render_announcements([old])[0]}~~"


RENDERERS: dict[ChangeType, EventRenderer] = {
    ChangeType.COURSE: _render_course,
    ChangeType.ASSIGNMENT: _render_assignment,
    ChangeType.ANNOUNCEMENT: _render_announcement,
}


def render_event(event: Event, tz: tzinfo,course) -> str:
    renderer = RENDERERS.get(event.type)
    return renderer(event, tz,course) if renderer else ""
