from dataclasses import dataclass
from typing import Any

from nonebot_plugin_canvas_lms.core.obj_type import ObjectType
from nonebot_plugin_canvas_lms.core.store import FullRecord

IGNORE_ITEM: frozenset = frozenset(
    [
        "read_state",
        "if_reminded",
    ]
)


@dataclass(slots=True)
class Event:
    """状态变化事件。

    :param course_id: 改变事件的课程。
    :param item_id: 改变的事件。
    :param type: 变化类型。
    :param diff: 变化对比。
    """

    course_id: str
    item_id: str | None
    type: ObjectType
    diff: tuple[Any, Any]

    @property
    def is_created(self) -> bool:
        return self.diff[0] is None

    @property
    def is_removed(self) -> bool:
        return self.diff[1] is None


def _compare(
    obj: dict[str, Any] | None,
    ignore: frozenset[str] = frozenset(),
) -> dict[str, Any] | None:
    if obj is None:
        return None
    return {k: v for k, v in obj.items() if k not in ignore}


def _diff_items(
    last: dict[str, dict[str, Any]],
    current: dict[str, dict[str, Any]],
    type: ObjectType,
    ignore: frozenset[str] = IGNORE_ITEM,
) -> list[Event]:
    events: list[Event] = []
    for course_id in current.keys() | last.keys():
        last_items = last.get(course_id, {})
        current_items = current.get(course_id, {})
        for item_id in last_items.keys() | current_items.keys():
            last_item = last_items.get(item_id)
            current_item = current_items.get(item_id)
            if _compare(last_item, ignore) != _compare(current_item, ignore):
                events.append(
                    Event(
                        course_id=course_id,
                        item_id=item_id,
                        type=type,
                        diff=(last_item, current_item),
                    )
                )
    return events


def diff(last: dict[str, Any], current: FullRecord) -> list[Event]:
    events: list[Event] = []

    last_courses = last.get("courses", {})
    current_courses = current.courses
    for course_id in last_courses.keys() | current_courses.keys():
        last_course = last_courses.get(course_id)
        current_course = current_courses.get(course_id)
        if last_course != current_course:
            events.append(
                Event(
                    course_id=course_id,
                    item_id=None,
                    type=ObjectType.COURSE,
                    diff=(last_course, current_course),
                )
            )

    events += _diff_items(
        last.get("assignments", {}),
        current.assignments,
        ObjectType.ASSIGNMENT,
    )

    events += _diff_items(
        last.get("announcements", {}),
        current.announcements,
        ObjectType.ANNOUNCEMENT,
    )

    return [
        e
        for e in events
        if e.course_id in current_courses or e.type is ObjectType.COURSE
    ]
