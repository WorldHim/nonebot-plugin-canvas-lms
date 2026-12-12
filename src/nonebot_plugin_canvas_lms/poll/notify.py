from collections import defaultdict
from datetime import tzinfo

from nonebot import get_bots
from nonebot.adapters.qq import Bot as QQBot
from nonebot.adapters.qq import Message, MessageSegment

from nonebot_plugin_canvas_lms.core.errors import CanvasUnavailableError
from nonebot_plugin_canvas_lms.core.keyboard import (
    ButtonEntry,
    build_keyboard,
)
from nonebot_plugin_canvas_lms.core.keyboard.attachment import (
    AttachmentData,
    AttachmentSrc,
    build_attachment_entry,
)
from nonebot_plugin_canvas_lms.core.store import CourseRecord, FullRecord
from nonebot_plugin_canvas_lms.poll.diff import Event, ObjectType
from nonebot_plugin_canvas_lms.poll.render import render_event, render_time_reminder

NOTIFY_TYPES = frozenset(ObjectType)

GROUP_TITLES: dict[ObjectType, str] = {
    ObjectType.COURSE: "Courses",
    ObjectType.ASSIGNMENT: "Assignments",
    ObjectType.ANNOUNCEMENT: "Announcements"
}


def _type_src_converter(type: ObjectType) -> AttachmentSrc | None:
    if type not in AttachmentSrc:
        return None
    return AttachmentSrc(type)


def _collect_attachment_items(events: list[Event]) -> list[ButtonEntry]:
    """获取推送里有附件的作业和公告。"""
    items: list[ButtonEntry] = []
    for e in events:
        if e.is_removed:
            continue
        type = _type_src_converter(e.type)
        if e.item_id is None or type is None:
            continue
        new = e.diff[1]
        if not new.get("has_file"):
            continue
        items.append(build_attachment_entry(
            AttachmentData(
                src=type,
                course_id=e.course_id,
                item_id=e.item_id,
            ),
            new.get("name", new.get("title", "")),
        ))
    return items

def _collect_reminder_attachment_items(
    current: FullRecord,
    reminders: list[tuple[str, str, int]],
) -> list[ButtonEntry]:
    """获取截止提醒里有附件的作业。"""
    items: list[ButtonEntry] = []
    for course_id, assignment_id, _stage in reminders:
        assignment = current.assignments[course_id][assignment_id]
        if not assignment.get("has_file"):
            continue
        items.append(build_attachment_entry(
            AttachmentData(
                src=AttachmentSrc.ASSIGNMENT,
                course_id=course_id,
                item_id=assignment_id,
            ),
            assignment.get("name") or "Assignment",
        ))
    return items



def _render_notify(
    courses: dict[str, CourseRecord],
    events: list[Event],
    tz: tzinfo,
) -> Message | None:
    groups: dict[ObjectType, list[str]] = defaultdict(list)
    for e in events:
        if e.type in NOTIFY_TYPES:
            line = render_event(courses, e, tz)
            if line:
                groups[e.type].append(line)
    if not groups:
        return None
    blocks = ["# Canvas updates:"]
    for type, title in GROUP_TITLES.items():
        updates = groups.get(type)
        if updates:
            blocks.append(f"## {title}")
            blocks.extend(f"- {u}" for u in updates)
    text = MessageSegment.markdown("\n".join(blocks))
    keyboard = build_keyboard(_collect_attachment_items(events))
    if keyboard is None:
        return Message(text)
    return text + keyboard


def _render_reminders(
    current: FullRecord,
    reminders: list[tuple[str, str, int]],
    tz: tzinfo,
) -> Message | None:
    if not reminders:
        return None

    blocks = ["# ⏰ Assignment Reminders"]
    for reminder in reminders:
        line = render_time_reminder(current, reminder, tz)
        blocks.append(f"- {line}")

    text = MessageSegment.markdown("\n".join(blocks))
    keyboard = build_keyboard(
        _collect_reminder_attachment_items(current, reminders)
    )
    if keyboard is None:
        return Message(text)
    return text + keyboard



async def send_notify(
    openid: str,
    courses: dict[str, CourseRecord],
    events: list[Event],
    tz: tzinfo,
) -> None:
    """推送 Canvas 更新。

    :param openid: 接收消息推送的用户。
    :param courses: 课程列表。
    :param events: 更新内容。
    :param tz: 展示时间的时区。
    :raise ActionFailed: 没有可用的 QQ Bot。
    """
    text = _render_notify(courses, events, tz)
    if text is None:
        return
    bot = next((b for b in get_bots().values() if isinstance(b, QQBot)), None)
    if bot is None:
        raise CanvasUnavailableError("No QQ bot connected")
    await bot.send_to_c2c(openid, text)


async def send_reminders(
    openid: str,
    current: FullRecord,
    reminders: list[tuple[str, str, int]],
    tz: tzinfo,
) -> None:
    """向订阅用户推送作业截止提醒。"""
    text = _render_reminders(current, reminders, tz)
    if text is None:
        return
    bot = next((b for b in get_bots().values() if isinstance(b, QQBot)), None)
    if bot is None:
        raise CanvasUnavailableError("No QQ bot connected")
    await bot.send_to_c2c(openid, text)
