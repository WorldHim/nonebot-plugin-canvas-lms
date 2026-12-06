from collections.abc import Sequence

from canvasapi.discussion_topic import DiscussionTopic

from nonebot_plugin_canvas_lms.core.store import AnnouncementRecord


def _render_announcement(a: DiscussionTopic | AnnouncementRecord):
    if isinstance(a, DiscussionTopic):
        return f"{'🔔' if a.read_state != 'read' else ''}[{a.title}]({a.html_url})"
    return f"{'🔔' if a['read_state'] != 'read' else ''}[{a['title']}]({a['html_url']})"


def render_announcements(announcements: Sequence[DiscussionTopic | AnnouncementRecord]) -> list[str]:
    """渲染公告列表。

    :param announcements: 公告列表。
    :returns: 渲染后的公告列表。
    """
    if not announcements:
        return ["Nothing there."]
    return [_render_announcement(a) for a in announcements]