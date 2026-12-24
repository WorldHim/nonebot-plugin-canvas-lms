from collections.abc import Sequence

from canvasapi.discussion_topic import DiscussionTopic

from ..core.store import AnnouncementRecord
from ..core.utils import get_field


def render_announcement(
    a: DiscussionTopic | AnnouncementRecord,
    detailed: bool = False,
) -> str:
    """渲染公告。

    :param a: 公告。
    :param detailed: 是否处于详情视图；正文由图片渲染单独处理。
    :returns: 渲染后的公告。
    """
    title = get_field(a, "title")
    html_url = get_field(a, "html_url")
    text = f"[{title}]({html_url})"
    if get_field(a, "read_state") != "read":
        text = "🔔" + text
    return text


def render_announcements(
    announcements: Sequence[DiscussionTopic | AnnouncementRecord],
) -> list[str]:
    """渲染公告列表。

    :param announcements: 公告列表。
    :returns: 渲染后的公告列表。
    """
    if not announcements:
        return ["Nothing there."]
    return [render_announcement(a) for a in announcements]
