from collections import defaultdict
from datetime import tzinfo

from nonebot import get_bots
from nonebot.adapters.qq import Bot as QQBot
from nonebot.adapters.qq import Message, MessageSegment

from nonebot_plugin_canvas_lms.core.errors import CanvasUnavailableError
from nonebot_plugin_canvas_lms.core.keyboard import (
    MAX_ROWS,
    ButtonEntry,
    build_keyboard_rows,
)
from nonebot_plugin_canvas_lms.core.keyboard.attachment import (
    AttachmentData,
    build_attachment_entry,
)
from nonebot_plugin_canvas_lms.core.keyboard.command import (
    build_command_entry,
    detail_command,
)
from nonebot_plugin_canvas_lms.core.obj_type import OBJECT_SPECS, ObjectType
from nonebot_plugin_canvas_lms.core.store import CourseRecord, FullRecord
from nonebot_plugin_canvas_lms.poll.diff import Event
from nonebot_plugin_canvas_lms.poll.render import render_event, render_time_reminder


def _collect_notify_items(events: list[Event]) -> list[list[ButtonEntry]]:
    """为每份提醒事件生成详情按钮，有附件时再添加附件按钮。"""
    rows: list[list[ButtonEntry]] = []
    for e in events:
        if e.is_removed:
            continue
        new = e.diff[1]
        if e.item_id is None:
            if e.type is not ObjectType.COURSE:
                continue
            name = new.get("name") or new.get("course_code") or "Course"
            rows.append(
                [
                    build_command_entry(
                        detail_command(ObjectType.COURSE, e.course_id),
                        label=f"📚 {name}",
                    )
                ]
            )
            continue
        name = new.get("name") or new.get("title") or "Assignment"
        course_id = e.course_id
        item_id = e.item_id
        row = [
            build_command_entry(
                detail_command(e.type, course_id, item_id),
                label=f"📄 {name}",
            )
        ]
        if OBJECT_SPECS[e.type].attachable and new.get("has_file"):
            row.append(
                build_attachment_entry(
                    AttachmentData(
                        src=e.type,
                        course_id=e.course_id,
                        item_id=e.item_id,
                    ),
                    raw_label=name,
                )
            )
        rows.append(row)
    return rows


def _collect_reminder_items(
    current: FullRecord,
    reminders: list[tuple[str, str, int]],
) -> list[list[ButtonEntry]]:
    """为每份作业生成详情按钮，有附件时再添加附件按钮。"""
    rows: list[list[ButtonEntry]] = []
    for course_id, assignment_id, _stage in reminders:
        assignment = current.assignments[course_id][assignment_id]
        name = assignment.get("name") or "Assignment"
        row = [
            build_command_entry(
                detail_command(ObjectType.ASSIGNMENT, course_id, assignment_id),
                label=f"📄 {name}",
            )
        ]
        if assignment.get("has_file"):
            row.append(
                build_attachment_entry(
                    AttachmentData(
                        src=ObjectType.ASSIGNMENT,
                        course_id=course_id,
                        item_id=assignment_id,
                    ),
                    raw_label=name,
                )
            )
        rows.append(row)
    return rows


def _render_notify(
    courses: dict[str, CourseRecord],
    events: list[Event],
    tz: tzinfo,
) -> Message | None:
    groups: dict[ObjectType, list[str]] = defaultdict(list)
    for e in events:
        line = render_event(courses, e, tz)
        if line:
            groups[e.type].append(line)
    if not groups:
        return None
    blocks = ["# 📬 Canvas updates"]
    for type, spec in OBJECT_SPECS.items():
        updates = groups.get(type)
        if updates:
            blocks.append(f"## {spec.title}")
            blocks.extend(f"- {u}" for u in updates)
    text = MessageSegment.markdown("\n".join(blocks))
    keyboard = build_keyboard_rows(_collect_notify_items(events))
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
    keyboard = build_keyboard_rows(_collect_reminder_items(current, reminders))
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
    if not events:
        return
    bot = next((b for b in get_bots().values() if isinstance(b, QQBot)), None)
    if bot is None:
        raise CanvasUnavailableError("No QQ bot connected")
    for start in range(0, len(events), MAX_ROWS):
        batch = events[start : start + MAX_ROWS]
        text = _render_notify(courses, batch, tz)
        if text is not None:
            await bot.send_to_c2c(openid, text)


async def send_reminders(
    openid: str,
    current: FullRecord,
    reminders: list[tuple[str, str, int]],
    tz: tzinfo,
) -> None:
    """向订阅用户推送作业截止提醒。"""
    if not reminders:
        return
    bot = next((b for b in get_bots().values() if isinstance(b, QQBot)), None)
    if bot is None:
        raise CanvasUnavailableError("No QQ bot connected")
    # 每份作业最多两个按钮，按双列键盘的行数分批，避免按钮被截断。
    for start in range(0, len(reminders), MAX_ROWS):
        batch = reminders[start : start + MAX_ROWS]
        text = _render_reminders(current, batch, tz)
        if text is not None:
            await bot.send_to_c2c(openid, text)
