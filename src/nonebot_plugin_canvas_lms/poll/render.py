from collections.abc import Callable
from datetime import tzinfo

from nonebot_plugin_canvas_lms.poll.diff import ChangeType, Event
from nonebot_plugin_canvas_lms.renderer import *

EventRenderer = Callable[[Event, tzinfo], str]


def _render_course(event: Event, _tz: tzinfo) -> str:
    old, new = event.diff
    if event.is_created:
        return render_courses([new])[0]
    if event.is_removed:
        return f"~~{render_courses([old])[0]}~~"
    return f"{render_courses([new])[0]} ← ~~{render_courses([old])[0]}~~"


def _render_assignment(event: Event, tz: tzinfo) -> str:
    old, new = event.diff
    if event.is_created:
        return render_assignments([new], tz)[0]
    if event.is_removed:
        return f"~~{render_assignments([old], tz)[0]}~~"
    return f"{render_assignments([new], tz)[0]} ← ~~{render_assignments([old], tz)[0]}~~"


def _render_announcement(event: Event, _tz: tzinfo) -> str:
    old, new = event.diff
    if event.is_created:
        return render_announcements([new])[0]
    if event.is_removed:
        return f"~~{render_announcements([old])[0]}~~"
    return f"{render_announcements([new])[0]} ← ~~{render_announcements([old])[0]}~~"


RENDERERS: dict[ChangeType, EventRenderer] = {
    ChangeType.COURSE: _render_course,
    ChangeType.ASSIGNMENT: _render_assignment,
    ChangeType.ANNOUNCEMENT: _render_announcement,
}


def render_event(event: Event, tz: tzinfo) -> str:
    renderer = RENDERERS.get(event.type)
    return renderer(event, tz) if renderer else ""
