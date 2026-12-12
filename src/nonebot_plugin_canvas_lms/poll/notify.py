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
    build_attachment_entry,
)
from nonebot_plugin_canvas_lms.core.obj_type import OBJECT_SPECS, ObjectType
from nonebot_plugin_canvas_lms.core.store import CourseRecord
from nonebot_plugin_canvas_lms.poll.diff import Event
from nonebot_plugin_canvas_lms.poll.render import render_event


def _collect_attachment_items(events: list[Event]) -> list[ButtonEntry]:
    """获取推送里有附件的作业和公告。"""
    items: list[ButtonEntry] = []
    for e in events:
        if e.is_removed or e.item_id is None:
            continue
        if not OBJECT_SPECS[e.type].attachable:
            continue
        new = e.diff[1]
        if not new.get("has_file"):
            continue
        items.append(build_attachment_entry(
            AttachmentData(
                src=e.type,
                course_id=e.course_id,
                item_id=e.item_id,
            ),
            new.get("name") or new.get("title") or "",
        ))
    return items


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
    keyboard = build_keyboard(_collect_attachment_items(events))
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
