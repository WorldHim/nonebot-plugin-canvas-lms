from collections import defaultdict
from datetime import tzinfo

from nonebot import get_bots
from nonebot.adapters.qq import Bot as QQBot
from nonebot.adapters.qq import MessageSegment

from nonebot_plugin_canvas_lms.core.errors import CanvasUnavailableError
from nonebot_plugin_canvas_lms.poll.diff import ChangeType, Event
from nonebot_plugin_canvas_lms.poll.render import render_event

NOTIFY_TYPES = frozenset(ChangeType)

GROUP_TITLES: dict[ChangeType, str] = {
    ChangeType.COURSE: "Courses",
    ChangeType.ASSIGNMENT: "Assignments",
    ChangeType.ANNOUNCEMENT: "Announcements"
}


def _render_notify(events: list[Event], tz: tzinfo,course) -> MessageSegment | None:
    groups: dict[ChangeType, list[str]] = defaultdict(list)
    for e in events:
        if e.type in NOTIFY_TYPES:
            line = render_event(e, tz,course)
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
    return MessageSegment.markdown("\n".join(blocks))


async def send_notify(
    openid: str,
    events: list[Event],
    tz: tzinfo,
    course
) -> None:
    """推送 Canvas 更新。
    
    :param openid: 接收消息推送的用户。
    :param events: 更新内容。
    :param tz: 展示时间的时区。
    :param course: 这门课的信息
    :raise ActionFailed: 没有可用的 QQ Bot。
    """
    text = _render_notify(events, tz, course)
    if text is None:
        return
    bot = next((b for b in get_bots().values() if isinstance(b, QQBot)), None)
    if bot is None:
        raise CanvasUnavailableError("No QQ bot connected")
    await bot.send_to_c2c(openid, text)