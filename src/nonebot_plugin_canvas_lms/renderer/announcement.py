from collections.abc import Sequence

from canvasapi.discussion_topic import DiscussionTopic

from nonebot_plugin_canvas_lms.core.store import AnnouncementRecord
from nonebot_plugin_canvas_lms.core.utils import get_field
from nonebot_plugin_canvas_lms.renderer.html2md import html_to_markdown, truncate_bytes


def _render_announcement(
    a: DiscussionTopic | AnnouncementRecord,
    detailed: bool = False,
) -> str:
    """渲染公告。

    :param announcements: 公告。
    :param detailed: 是否显示正文内容。
    :returns: 渲染后的公告。
    """
    title = get_field(a, 'title')
    html_url = get_field(a, 'html_url')
    text = f"[{title}]({html_url})"
    if get_field(a, 'read_state') != 'read':
        text = '🔔' + text
    if not detailed:
        return text
    detail = truncate_bytes(html_to_markdown(get_field(a, "message")))
    return f"{text}\n\n{detail}" if detail else text

def render_announcements(announcements: Sequence[DiscussionTopic | AnnouncementRecord]) -> list[str]:
    """渲染公告列表。

    :param announcements: 公告列表。
    :returns: 渲染后的公告列表。
    """
    if not announcements:
        return ["Nothing there."]
    return [_render_announcement(a) for a in announcements]