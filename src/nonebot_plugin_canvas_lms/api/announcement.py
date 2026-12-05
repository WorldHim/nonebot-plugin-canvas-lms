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
