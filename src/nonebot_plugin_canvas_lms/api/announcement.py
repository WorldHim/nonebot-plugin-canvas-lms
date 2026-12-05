from canvasapi.discussion_topic import DiscussionTopic

from nonebot_plugin_canvas_lms.api.client import get_canvas, run_canvas_call
from nonebot_plugin_canvas_lms.core.config import Config


async def list_announcements(config: Config, course_ids: list[int]) -> list[DiscussionTopic]:
    """列出指定课程公告。

    :param config: 配置项。
    :param course_ids: 待查询的课程列表。
    :returns: 公告列表。
    """
    canvas = get_canvas(config)
    return await run_canvas_call(canvas, lambda canvas: list(canvas.get_announcements(course_ids)))


def format_announcements(announcements: list[DiscussionTopic]) -> str:
    """格式化公告列表。

    :param announcements: 公告列表。
    :returns: 格式化后的公告列表。
    """
    if not announcements:
        return "Nothing there"
    return "\n".join(
        f"- {"🔔" if a.read_state != "read" else ""}"
        f"[{a.title}]({a.html_url})"
        for a in announcements
    )